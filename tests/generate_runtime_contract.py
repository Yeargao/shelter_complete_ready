"""Generate the actual FastAPI + semantic registry contract on disposable SQLite.

No production connection, no provider calls, no credentials or business records
in the output. This is a runtime contract, not a full workflow acceptance claim.
"""
import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import subprocess

from test_agent_live_api import DialogueTests

ROOT = Path(__file__).resolve().parents[1]


def resolve_schema(schema, spec):
    if "$ref" in schema:
        path = schema["$ref"]
        if not path.startswith("#/components/schemas/"):
            raise ValueError("unexpected schema ref")
        return spec["components"]["schemas"][path.rsplit("/", 1)[1]]
    return schema


def validate_endpoints(spec, rules):
    result = []
    for rule in rules:
        path, method = rule["path"], rule["method"]
        operation = spec.get("paths", {}).get(path, {}).get(method)
        if operation is None:
            raise AssertionError("runtime route missing: " + method + " " + path)
        schema = operation.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema", {})
        body = resolve_schema(schema, spec)
        required_body = sorted(body.get("required", []))
        params = operation.get("parameters", [])
        required_query = sorted(p["name"] for p in params if p.get("in") == "query" and p.get("required"))
        if not set(rule.get("required_body", [])).issubset(required_body):
            raise AssertionError("required body parameters missing: " + path)
        if not set(rule.get("required_query", [])).issubset(required_query):
            raise AssertionError("required query parameters missing: " + path)
        result.append({"path": path, "method": method, "required_body": required_body,
                       "body_properties": body.get("properties", {}), "parameters": params})
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    policy = json.loads((ROOT / "stages/DOCUMENT_SYNC.json").read_text(encoding="utf-8"))
    os.environ.update(LLM_ENABLED="0", GEMINI_API_KEY="", GOOGLE_API_KEY="",
                      SHELTER_PHOTO_BUCKET="", SHELTER_REQUIRE_OBJECT_STORAGE="0")
    DialogueTests.setUpClass()
    try:
        import chat_semantic
        spec = DialogueTests.main.app.openapi()
        endpoints = validate_endpoints(spec, policy["runtime_api"])
        functions = {name: asdict(value) for name, value in sorted(chat_semantic.FUNCTIONS.items())}
        schemas = {cls.__name__: cls.model_json_schema()
                   for cls in (chat_semantic.SemanticSelection, chat_semantic.QueryTimeSelection)}
        for name, schema in schemas.items():
            allowed = set(schema["properties"]["function"]["enum"]) - {"abstain"}
            if not allowed.issubset(functions):
                raise AssertionError("unregistered model function in " + name)
        for name, function in functions.items():
            if function["name"] != name or function["writes"] and not function["confirmation"]:
                raise AssertionError("unsafe or inconsistent function spec: " + name)
        report = {"revision": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                  "source_fingerprint": hashlib.sha256(json.dumps(
                      {"endpoints": endpoints, "functions": functions, "schemas": schemas},
                      sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest(),
                  "endpoints": endpoints, "functions": functions, "schemas": schemas,
                  "scope": "registered runtime routes and bounded semantic registry; not all application functions"}
        args.output.write_text(json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"runtime_routes": len(endpoints), "registry_functions": sorted(functions),
                          "source_fingerprint": report["source_fingerprint"]}, ensure_ascii=False))
    finally:
        DialogueTests.tearDownClass()


if __name__ == "__main__":
    main()
