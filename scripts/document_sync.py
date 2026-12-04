"""Deterministic document impact and lifecycle audit. No LLM or graph.json reads."""
import argparse
import ast
import fnmatch
import hashlib
import json
import posixpath
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

import document_governance as governance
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


def protected_errors(before, after, policy):
    errors = []
    for path in changes(before, after):
        if path in before and matches(path, policy["immutable"]):
            errors.append("protected evidence modified/deleted: " + path)
        elif path in before and path not in after and matches(path, policy["protected"]):
            errors.append("protected file deleted: " + path)
    return errors


def append_only_errors(snapshots):
    """Check every recorded version, not only the original frozen prefix."""
    errors = []
    for (old_rev, old), (new_rev, new) in zip(snapshots, snapshots[1:]):
        if new is None or old is None or not new.startswith(old):
            errors.append("append-only evidence rewritten: " + old_rev + " -> " + new_rev)
    return errors


def check_append_history(path, revision, bootstrap):
    try:
        subprocess.run(["git", "merge-base", "--is-ancestor", bootstrap, revision],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        return ["append-only baseline not an ancestor: " + path]
    revisions = [bootstrap] + git("rev-list", "--first-parent", "--reverse",
                                 bootstrap + ".." + revision, "--", path).decode().splitlines()
    snapshots = []
    for rev in revisions:
        try:
            content = git("show", rev + ":" + path)
        except subprocess.CalledProcessError:
            content = None
        snapshots.append((rev, content))
    return [path + ": " + error for error in append_only_errors(snapshots)]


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
        all_dependencies.update(initial)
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
        bound = (receipt.get("source_fingerprint") == fp
                 and receipt.get("document_blob") == document_sha
                 and bool(receipt.get("reason", "").strip()))
        verified = bound and receipt.get("status", "reviewed") == "reviewed"
        acknowledged = bound and receipt.get("status") == "pending"
        impacted = sorted(set(changed) & (set(current) | set(initial)))
        state = "CURRENT" if verified else ("STALE" if current != initial or receipt else "UNKNOWN")
        if not verified:
            pending.append({"id": name, "document": doc, "state": state,
                            "changed_sources": changes(initial, current),
                            "source_fingerprint": fp, "document_blob": document_sha,
                            "acknowledged_pending": acknowledged,
                            "required": "review content, then explicitly record source fingerprint and document blob"})
        if state == "STALE" and group.get("critical", True) and not acknowledged:
            errors.append("critical document requires review: " + name)
        groups.append({"id": name, "document": doc, "state": state,
                       "authorities": group["authorities"], "dependencies": sorted(current),
                       "tests": group.get("tests", []), "source_fingerprint": fp,
                       "document_blob": document_sha, "impacted_by_diff": impacted,
                       "review": receipt if verified or acknowledged else None})
    for before in (baseline, comparison):
        for error in protected_errors(before, rows, policy):
            if error not in errors:
                errors.append(error)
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


def graph_impacts(index, changed, groups, max_nodes=60, depth=2):
    """Use existing bounded module leads, never re-extract or emit the graph."""
    seeds = sorted(p for p in changed if graphify.eligible(p))
    frontier = seeds[:max_nodes]
    visited = set(frontier)
    missing, edges = [], []
    truncated = len(seeds) > max_nodes
    for _ in range(depth):
        nxt = []
        for path in frontier:
            key = hashlib.sha256(path.encode()).hexdigest()[:16] + ".md"
            page = index / "modules" / key
            if not page.is_file():
                missing.append(path)
                continue
            for direction, other, relation in re.findall(
                    r"^- (in|out): \x60([^\x60]+)\x60 \(([^)]+)\)$", page.read_text(encoding="utf-8"), re.M):
                if len(edges) >= 120:
                    truncated = True
                    break
                edges.append({"path": path, "other": other, "direction": direction, "relation": relation})
                if other not in visited:
                    if len(visited) >= max_nodes:
                        truncated = True
                        continue
                    visited.add(other)
                    nxt.append(other)
        frontier = sorted(nxt)
    impacted = []
    for group in groups:
        overlap = sorted(visited.intersection(group["dependencies"]) - set(seeds))
        if overlap:
            impacted.append({"id": group["id"], "document": group["document"], "via": overlap,
                             "classification": "possible_stale", "requires_content_review": True})
    return {"seed_count": len(seeds), "visited": sorted(visited), "edges": edges,
            "missing_module_pages": sorted(set(missing)), "truncated": truncated,
            "possible_impacts": impacted, "coverage": "bounded static leads, not proof of absence"}


def check_reference(reference, content):
    """Check explicitly registered Python definitions and optional line anchors."""
    syntax = ast.parse(content)
    if "endpoint" in reference:
        method = reference["method"].lower()
        path = reference["endpoint"]
        for node in ast.walk(syntax):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for decorator in node.decorator_list:
                if (isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute)
                        and decorator.func.attr == method and decorator.args
                        and isinstance(decorator.args[0], ast.Constant)
                        and decorator.args[0].value == path):
                    return None
        return "registered literal endpoint not found: " + method.upper() + " " + path
    if "symbol" not in reference:
        return None
    symbol = reference["symbol"]
    nodes = [n for n in ast.walk(syntax) if isinstance(
        n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == symbol]
    if not nodes:
        return "symbol not found: " + symbol
    if "line" in reference and all(n.lineno != reference["line"] for n in nodes):
        return "line moved: " + symbol
    return None


def active_state(content, expected_branch=None, expected_pr=None):
    """Only the top current block is authoritative; do not inspect historical prose."""
    active = content.split("\n---\n", 1)[0]
    pairs = re.findall(r"^- (Active branch|Active PR|Active phase|N2 gate|N3 state|NF state): ([^\n]+)$", active, re.M)
    state = dict(pairs)
    errors = ["duplicate active checkpoint field: " + key for key in sorted(state)
              if sum(name == key for name, _ in pairs) > 1]
    for key in ("Active branch", "Active PR", "Active phase", "N2 gate", "N3 state", "NF state"):
        if key not in state:
            errors.append("missing active checkpoint field: " + key)
    if expected_branch and state.get("Active branch") != expected_branch:
        errors.append("active branch mismatch")
    if expected_pr and state.get("Active PR") != str(expected_pr):
        errors.append("active PR mismatch")
    if state.get("Active phase") not in ("N1", "N2", "N3", "NF"):
        errors.append("invalid active phase")
    if state.get("N2 gate") not in ("IN_PROGRESS", "VERIFIED", "BLOCKED"):
        errors.append("invalid N2 gate")
    authorized_parallel = ("- N3 early-start authorization: USER_2026-11-29" in active.splitlines()
                           and state.get("Active phase") == "N3"
                           and state.get("N3 state") == "IN_PROGRESS"
                           and state.get("NF state") == "NOT_STARTED")
    if state.get("N2 gate") != "VERIFIED" and not authorized_parallel and (
            state.get("N3 state") != "NOT_STARTED" or state.get("NF state") != "NOT_STARTED"
            or state.get("Active phase") in ("N3", "NF")):
        errors.append("N3/NF cannot start before N2 verification")
    return state, errors


def operational_errors(report):
    """Operational CI enforces structural integrity, not human review receipts.

    Preserve the full legacy findings and pending states for research. Only an
    exact known pending-document review finding is advisory in this mode.
    """
    advisory = {"critical document requires review: " + group["id"]
                for group in report["pending"] if group["state"] == "STALE"}
    return [error for error in report["errors"] if error not in advisory]


def final_errors(report):
    errors = []
    if report.get("active_state") and report["active_state"].get("N2 gate") != "VERIFIED":
        errors.append("final acceptance requires N2 verification; early N3 start is not acceptance")
    if report.get("active_state") and report["active_state"].get("N3 state") != "VERIFIED":
        errors.append("final acceptance requires N3 verification")
    if report["graphify"]["status"] != "fresh":
        errors.append("final acceptance requires fresh Graphify")
    if report["pending"]:
        errors.append("final acceptance requires all managed documents reviewed")
    impacts = report.get("graph_impact", {})
    if (report["unmapped_changed_source"] or impacts.get("truncated")
            or impacts.get("missing_module_pages") or impacts.get("possible_impacts")) and not report.get("coverage_reviewed"):
        errors.append("final acceptance requires changed-source and Graphify impact coverage review")
    if any(not item.get("reviewed") for item in report.get("protected_review", [])):
        errors.append("final acceptance requires protected change review")
    return errors


def audit(revision, base, index=None, allow_prior_index=False, expected_branch=None, expected_pr=None):
    revision = git("rev-parse", revision + "^{commit}").decode().strip()
    base = git("rev-parse", base + "^{commit}").decode().strip()
    rows = tree(revision)
    policy = json.loads(blob(revision, POLICY, rows))
    reviews = json.loads(blob(revision, RECEIPTS, rows))
    receipts = reviews.get("documents", {})
    baseline = tree(policy["bootstrap_source"])
    comparison = tree(base)
    report = evaluate(revision, base, policy, receipts, rows, baseline, comparison)
    report["active_state"], state_errors = active_state(blob(revision, "CHECKPOINT.md", rows), expected_branch, expected_pr)
    report["errors"].extend(state_errors)
    report["protected_review"] = []
    for path in sorted(p for p in baseline if matches(p, policy.get("append_only", []))):
        report["errors"].extend(check_append_history(path, revision, policy["bootstrap_source"]))
        if path in comparison:
            if path not in rows or not git("show", revision + ":" + path).startswith(git("show", base + ":" + path)):
                report["errors"].append("append-only evidence differs from PR base prefix: " + path)
    report["unreviewed_deletions"] = []
    for path in sorted(set(comparison) - set(rows)):
        if matches(path, policy["generated"]):
            continue
        receipt = reviews.get("deletions", {}).get(path, {})
        replacement = receipt.get("replacement")
        if (receipt.get("old_blob") != comparison[path][2] or not receipt.get("reason", "").strip()
                or (replacement is not None and replacement not in rows)):
            report["unreviewed_deletions"].append(path)
    if report["unreviewed_deletions"]:
        report["errors"].append("non-generated deletion requires explicit safety review")
    for path in changes(baseline, rows):
        if path not in baseline:
            continue
        if matches(path, policy.get("append_only", [])):
            continue
        elif path in rows and matches(path, policy["protected"]) and not matches(path, policy["immutable"]):
            report["protected_review"].append({"path": path, "old_blob": baseline[path][2],
                                                "new_blob": rows[path][2], "requires_review": True})
    report["invalid_links"] = []
    for group in report["groups"]:
        issues = local_links(group["document"], blob(revision, group["document"], rows), rows)
        report["invalid_links"].extend(issues)
    if report["invalid_links"]:
        report["errors"].append("managed documentation contains broken relative file links")
    report["invalid_references"] = []
    for group in policy["groups"]:
        for reference in group.get("references", []):
            path = reference["path"]
            try:
                issue = check_reference(reference, blob(revision, path, rows))
            except (ValueError, SyntaxError, UnicodeError) as exc:
                issue = str(exc)
            if issue:
                report["invalid_references"].append({"group": group["id"], "reference": reference, "issue": issue})
    if report["invalid_references"]:
        report["errors"].append("registered source reference invalid")
    if index is not None:
        report["graphify"] = graphify.verify(index, revision, check_worktree=False, check_graph=True)
        status = report["graphify"]["status"]
        usable = status == "fresh"
        if status == "stale" and allow_prior_index:
            prior = graphify.verify(index, report["graphify"]["source_sha"], check_worktree=False, check_graph=True)
            if prior["status"] == "fresh":
                report["graphify"]["status"] = "prior_graph_only"
                usable = True
        if not usable:
            report["errors"].append("Graphify index not fresh or verified prior snapshot")
        else:
            report["graph_impact"] = graph_impacts(index, report["changed"], report["groups"])
            if status == "fresh":
                for entry in report["files"]:
                    if entry["generation"] == "GENERATED" and entry["path"].startswith("graphify-out/"):
                        entry["state"] = "CURRENT"
    else:
        report["graphify"] = {"status": "not_checked"}
    # Explicit coverage/protection/lifecycle attestations are bound to the exact
    # relevant contents. No receipt is created automatically by running audit.
    coverage = {"unmapped": {p: rows.get(p, comparison.get(p))[2] for p in report["unmapped_changed_source"]},
                "graph_source": report["graphify"].get("source_fingerprint"),
                "impact": report.get("graph_impact", {})}
    report["coverage_fingerprint"] = digest(coverage)
    receipt = reviews.get("coverage", {})
    report["coverage_reviewed"] = (receipt.get("fingerprint") == report["coverage_fingerprint"]
                                   and bool(receipt.get("reason", "").strip()))
    for item in report["protected_review"]:
        receipt = reviews.get("protected", {}).get(item["path"], {})
        item["reviewed"] = (receipt.get("old_blob") == item["old_blob"]
                            and receipt.get("new_blob") == item["new_blob"]
                            and bool(receipt.get("reason", "").strip()))
    entries = {entry["path"]: entry for entry in report["files"]}
    for path, receipt in reviews.get("lifecycle", {}).items():
        entry = entries.get(path)
        state = receipt.get("state")
        replacement = receipt.get("replacement")
        if (entry is None or receipt.get("blob") != entry["blob"]
                or state not in ("REDUNDANT", "DEPRECATED", "ARCHIVED")
                or not receipt.get("reason", "").strip()
                or (replacement is not None and (replacement == path or replacement not in entries))
                or entry["protection"] == "PROTECTED"):
            report["errors"].append("invalid lifecycle review: " + path)
        else:
            entry["state"] = state
            entry["replacement"] = replacement
            entry["lifecycle_review"] = receipt
    if "governance_shadow" in policy:
        verified = governance.graph_integrity(index, revision, report["graphify"]["status"])
        try:
            report["governance"] = governance.report_for(
                report, policy, rows, comparison,
                lambda rev, path: blob(rev, path, rows if rev == revision else comparison),
                graph_verified=verified)
        except (KeyError, ValueError, TypeError) as exc:
            report["errors"].append("DEPENDENCY_MAPPING_INVALID: " + str(exc))
        if report["graphify"]["status"] == "fresh" and not verified:
            report["errors"].append("GRAPH_INDEX_STALE: derived pages or pinned extractor do not match")
    return report


def render_summary(report):
    lines = ["# Document impact report", "", "Revision: " + report["revision"],
             "Graphify: " + report["graphify"]["status"], ""]
    lines.append("## Pending managed documentation")
    for item in report["pending"]:
        lines.append("- " + item["id"] + ": " + item["state"] + " — " + item["document"])
        for path in item["changed_sources"]:
            lines.append("  - changed: " + path)
    lines.extend(["", "## Review and consistency", "- Coverage fingerprint: " + report["coverage_fingerprint"],
                  "- Coverage reviewed: " + str(report["coverage_reviewed"]),
                  "- Unmapped changed sources: " + str(len(report["unmapped_changed_source"])),
                  "- Exact duplicate candidates: " + str(len(report["duplicate_candidates"])),
                  "- Confirmed reference/link errors: " + str(len(report["invalid_references"]) + len(report["invalid_links"])),
                  "- Gate errors: " + str(len(report["errors"]))])
    lines.extend("- " + error for error in report["errors"])
    for group in report.get("governance", {}).get("groups", []):
        lines.append("- " + group["group"] + " " + group["impact"] + " " + ", ".join(group["reason_codes"]))
    plan = report.get("governance", {}).get("operational_shadow")
    if plan:
        lines.extend(["", "## Owner operational shadow — not authorization",
                      "- Policy migration required: " + str(plan["policy_migration_required"]),
                      "- Non-review errors: " + str(len(plan["nonreview_errors"])),
                      "- Coverage review required: " + str(plan["coverage_review_required"])])
        lines.extend("- " + item["group"] + ": " + item["route"] for item in plan["requirements"])
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--base", required=True)
    parser.add_argument("--index", type=Path)
    parser.add_argument("--allow-prior-index", action="store_true", help="use verified prior snapshot for impact leads, not freshness acceptance")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--check", action="store_true", help="legacy receipt-enforcing document audit")
    parser.add_argument("--operational-check", action="store_true", help="automatic integrity audit; pending human review remains advisory")
    parser.add_argument("--impact-only", action="store_true", help="emit shadow impact for committed base/head; excludes uncommitted files")
    parser.add_argument("--proposed-path", action="append", default=[], help="unimplemented change; impact-only planning report, always unresolved")
    parser.add_argument("--final", action="store_true", help="strict final documentation gate")
    parser.add_argument("--expected-branch")
    parser.add_argument("--expected-pr")
    args = parser.parse_args()
    if (sum((args.final, args.check, args.operational_check, args.impact_only)) > 1
            or args.proposed_path and not args.impact_only):
        parser.error("planning and release/check modes must run separately")
    try:
        report = audit(args.revision, args.base, args.index, args.allow_prior_index, args.expected_branch, args.expected_pr)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        error = {"reason_code":"CHECK_EXECUTION_ERROR", "base":args.base, "head":args.revision,
                 "reason":str(exc), "required_action":governance.ACTIONS["CHECK_EXECUTION_ERROR"]}
        args.output.write_text(json.dumps(error, indent=2) + "\n")
        print(json.dumps(error))
        return 2
    if args.impact_only:
        impact = report.get("governance", {"errors": report["errors"] or ["POLICY_MIGRATION_REQUIRED"]})
        if args.proposed_path:
            impact["proposed_paths"] = sorted(set(args.proposed_path))
            impact["planning_status"] = "IMPACT_UNKNOWN"
            for group in impact.get("groups", []):
                group.update(impact="UNKNOWN", authorized_reviewer_required=True)
                group["reason_codes"] = sorted(set(group["reason_codes"]) | {"IMPACT_UNKNOWN"})
        args.output.write_text(json.dumps(impact, indent=2, sort_keys=True) + "\n")
        return 2 if "errors" in impact else int(bool(args.proposed_path or report["errors"] or
            any(g["impact"] == "UNKNOWN" or g["authorized_reviewer_required"] for g in impact["groups"])))
    if args.operational_check:
        report["operational_errors"] = operational_errors(report)
        report["operational_review_advisories"] = [error for error in report["errors"]
                                                   if error not in report["operational_errors"]]
        report["research_acceptance_verified"] = False
    if args.final:
        report["errors"].extend(final_errors(report))
    args.output.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    if args.summary:
        args.summary.write_text(render_summary(report), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("pending", "errors", "duplicate_candidates", "unmapped_changed_source", "graphify", "invalid_references", "active_state", "protected_review", "coverage_fingerprint", "coverage_reviewed", "unreviewed_deletions")}, ensure_ascii=False, indent=2))
    if "graph_impact" in report:
        print(json.dumps({"graph_impact": report["graph_impact"]}, ensure_ascii=False, indent=2))
    if args.operational_check:
        print(json.dumps({key: report[key] for key in ("operational_errors", "operational_review_advisories", "research_acceptance_verified")}))
        return int(bool(report["operational_errors"]))
    return 1 if (args.check or args.final) and report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
