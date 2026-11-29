"""Deterministic document impact and lifecycle audit. No LLM or graph.json reads."""
import argparse
import fnmatch
import hashlib
import json
import posixpath
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

import graphify_retrieval as graphify

POLICY = "stages/DOCUMENT_SYNC.json"
RECEIPTS = "stages/DOCUMENT_REVIEWS.json"


def git(*args):
    return graphify.git(*args)


def tree(revision):
    result = {}
    for line in git("ls-tree", "-r", "-z", revision).split(b"\0"):
        if line:
            info, name = line.split(b"\t", 1)
            mode, kind, sha = info.decode("ascii").split()
            result[name.decode("utf-8")] = (mode, kind, sha)
    return result


def blob(revision, path, rows):
    if path not in rows or rows[path][:2] not in (("100644", "blob"), ("100755", "blob")):
        raise ValueError("Not a regular tracked file: " + path)
    return git("show", revision + ":" + path).decode("utf-8-sig")


def matches(path, patterns):
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def source_rows(rows, patterns):
    return {p: v[2] for p, v in rows.items() if matches(p, patterns)}


def digest(rows):
    return graphify.fingerprint(rows)


def changes(before, after):
    return sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))


def local_links(path, content, rows):
    """Only explicit Markdown relative file links, not examples in fenced code.
    Anchors, external URLs and inline prose are intentionally not certified.
    """
    issues = []
    fenced = False
    for number, line in enumerate(content.splitlines(), 1):
        if re.match(r"^\s*(?:\x60{3,}|~{3,})", line):
            fenced = not fenced
            continue
        if fenced:
            continue
        for match in re.finditer(r"\]\(([^()\s]+)\)", line):
            target = unquote(match.group(1).split("#", 1)[0])
            if not target or target.startswith(("/", "//")) or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
            if resolved not in rows and not any(p.startswith(resolved + "/") for p in rows):
                issues.append({"path": path, "line": number, "target": resolved})
    return issues


def evaluate(revision, base, policy, receipts, rows, baseline, comparison):
    """Evaluate metadata and only the managed documents, not the entire source."""
    errors, pending, groups = [], [], []
    changed = changes(comparison, rows)
    all_dependencies = set()
    for group in policy["groups"]:
        name, doc, patterns = group["id"], group["document"], group["sources"]
        current = source_rows(rows, patterns)
        initial = source_rows(baseline, patterns)
        all_dependencies.update(current)
        if not current or doc not in rows:
            errors.append("missing authority/dependency: " + name)
            continue
        for authority in group["authorities"]:
            if authority not in rows:
                errors.append("missing authority: " + authority)
        for test in group.get("tests", []):
            if test not in rows:
                errors.append("missing test: " + test)
        fp = digest(current)
        document_sha = rows[doc][2]
        receipt = receipts.get(name, {})
        verified = (receipt.get("source_fingerprint") == fp
                    and receipt.get("document_blob") == document_sha
                    and bool(receipt.get("reason", "").strip()))
        impacted = sorted(set(changed) & (set(current) | set(initial)))
        state = "CURRENT" if verified else ("STALE" if current != initial or receipt else "UNKNOWN")
        if not verified:
            pending.append({"id": name, "document": doc, "state": state,
                            "changed_sources": changes(initial, current),
                            "required": "review content, then explicitly record source fingerprint and document blob"})
        if state == "STALE" and group.get("critical", True):
            errors.append("critical document requires review: " + name)
        groups.append({"id": name, "document": doc, "state": state,
                       "authorities": group["authorities"], "dependencies": sorted(current),
                       "tests": group.get("tests", []), "source_fingerprint": fp,
                       "document_blob": document_sha, "impacted_by_diff": impacted,
                       "review": receipt if verified else None})
    for path in changes(comparison, rows):
        if path in comparison and matches(path, policy["immutable"]):
            errors.append("protected evidence modified/deleted: " + path)
        elif path in comparison and path not in rows and matches(path, policy["protected"]):
            errors.append("protected file deleted: " + path)
    unknown_receipts = sorted(set(receipts) - {g["id"] for g in policy["groups"]})
    errors.extend("unknown review id: " + key for key in unknown_receipts)
    by_doc = {g["document"]: g for g in groups}
    entries = []
    for path, info in sorted(rows.items()):
        generated = matches(path, policy["generated"])
        historical = matches(path, policy["historical"])
        protected = matches(path, policy["protected"] + policy["immutable"])
        group = by_doc.get(path)
        linked = [g for g in groups if path in g["dependencies"]]
        state = group["state"] if group else ("ARCHIVED" if historical else "UNKNOWN")
        entries.append({"path": path, "blob": info[2], "state": state,
                        "generation": "GENERATED" if generated else "MANUAL",
                        "protection": "PROTECTED" if protected else "REVIEW_REQUIRED",
                        "module": path.split("/")[0] if "/" in path else "project",
                        "purpose": "managed documentation" if group else
                        ("declared source authority/dependency" if linked else "unclassified"),
                        "dependencies": group["dependencies"] if group else [],
                        "authorities": group["authorities"] if group else [],
                        "affected_documents": sorted(g["document"] for g in linked),
                        "tests": sorted(set(t for g in linked + ([group] if group else []) for t in g["tests"])),
                        "source_fingerprint": group["source_fingerprint"] if group else None,
                        "last_verified": group["review"] if group else None,
                        "auto_update": generated, "auto_delete": False,
                        "replacement": None})
    # Exact duplicate candidates only; never delete or assume unreferenced means dead.
    duplicates = {}
    for entry in entries:
        if entry["path"].endswith(".md") and entry["generation"] == "MANUAL":
            duplicates.setdefault(entry["blob"], []).append(entry["path"])
    return {"revision": revision, "base": base, "changed": changed,
            "groups": groups, "pending": pending, "errors": errors, "files": entries,
            "duplicate_candidates": sorted(v for v in duplicates.values() if len(v) > 1),
            "unmapped_changed_source": [p for p in changed if graphify.eligible(p) and p not in all_dependencies]}


def audit(revision, base, index=None):
    revision = git("rev-parse", revision + "^{commit}").decode().strip()
    base = git("rev-parse", base + "^{commit}").decode().strip()
    rows = tree(revision)
    policy = json.loads(blob(revision, POLICY, rows))
    receipts = json.loads(blob(revision, RECEIPTS, rows))
    baseline = tree(policy["bootstrap_source"])
    comparison = tree(base)
    report = evaluate(revision, base, policy, receipts, rows, baseline, comparison)
    report["invalid_links"] = []
    for group in report["groups"]:
        issues = local_links(group["document"], blob(revision, group["document"], rows), rows)
        report["invalid_links"].extend(issues)
    if report["invalid_links"]:
        report["errors"].append("managed documentation contains broken relative file links")
    if index is not None:
        report["graphify"] = graphify.verify(index, revision, check_worktree=False, check_graph=True)
        if report["graphify"]["status"] != "fresh":
            report["errors"].append("Graphify index not fresh")
    else:
        report["graphify"] = {"status": "not_checked"}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--base", required=True)
    parser.add_argument("--index", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = audit(args.revision, args.base, args.index)
    args.output.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("pending", "errors", "duplicate_candidates", "unmapped_changed_source", "graphify")}, ensure_ascii=False, indent=2))
    return 1 if args.check and report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
