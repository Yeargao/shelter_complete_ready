"""P17 read-only migration analysis. The current document gate retains authority."""

import ast
import fnmatch
import hashlib
import json
import re
from collections import deque
from functools import lru_cache

from build_graphify_index import TOPICS, UPSTREAM_SHA, page_hashes
from graphify_retrieval import fingerprint, manifest

VERSION = "p17-dg/v1"
GOVERNANCE = {
    "AGENTS.md",
    "CODEOWNERS",
    "docs/CODEOWNERS",
    ".github/CODEOWNERS",
    "stages/DOCUMENT_SYNC.json",
    "stages/DOCUMENT_REVIEWS.json",
    "stages/DOCUMENT_SYNC.md",
    "scripts/document_sync.py",
    "scripts/document_governance.py",
    "scripts/document_review.py",
    "scripts/build_graphify_index.py",
    "scripts/graphify_retrieval.py",
    "scripts/deployment_gate.py",
}
PROGRESS = {
    "CHECKPOINT.md",
    "PROGRESS.md",
    "BLOCKERS.md",
    "DECISIONS.md",
    "TEST_EVIDENCE.md",
}
ACTIONS = {
    "DOCUMENT_STALE": "Correct the referenced authority or broken link.",
    "DEPENDENCY_MAPPING_INVALID": "Repair the contract map and obtain governance review.",
    "IMPACT_UNKNOWN": "Inspect unresolved sources and transitive consumers.",
    "REVIEW_REQUIRED": "Request an authorized content review for the listed scope.",
    "REVIEW_STALE": "Revalidate the document and its changed dependencies.",
    "REVIEW_UNTRUSTED": "Obtain independent, version-bound reviewer evidence.",
    "GRAPH_INDEX_STALE": "Rebuild and verify the index for the tested source.",
    "POLICY_MIGRATION_REQUIRED": "Submit the governance change to the protected baseline authority.",
    "CHECK_EXECUTION_ERROR": "Correct the tool or input and rerun against the same base and head.",
}


def is_governance(path):
    return (
        path in GOVERNANCE or path.startswith((".github/workflows/", "tests/test_document_"))
    )


def catalogue(policy, files):
    groups = {group["id"]: group for group in policy["groups"]}
    if len(groups) != len(policy["groups"]):
        raise ValueError("duplicate document group")
    spec = policy.get("governance_shadow", {})
    if spec.get("version") != VERSION:
        raise ValueError("unsupported governance catalogue version")
    contracts = {}
    for contract in spec["contracts"]:
        key = contract["id"]
        if (
            key in contracts
            or not re.fullmatch(r"[A-Z][A-Z0-9.-]+", key)
            or contract["authority_group"] not in groups
            or contract["source"] not in files
            or not set(contract["groups"]) <= groups.keys()
        ):
            raise ValueError("invalid contract: " + key)
        contracts[key] = contract
    for key, contract in contracts.items():
        if not set(contract["requires"]) <= contracts.keys():
            raise ValueError("unresolved dependency: " + key)
    if len({g["document"] for g in groups.values()}) != len(groups) or any(
        g["document"] not in files for g in groups.values()
    ):
        raise ValueError("duplicate or missing document authority")
    allowed_classes = {"safety", "active-requirements", "architecture", "governance"}
    if not set(spec["document_classes"].values()) <= allowed_classes:
        raise ValueError("invalid document classification")
    if set(spec["document_classes"]) != groups.keys():
        raise ValueError("missing or unknown document classification")
    return contracts


@lru_cache(maxsize=32)
def symbol_names(source):
    names = set()

    def visit(node, parents):
        for child in ast.iter_child_nodes(node):
            prefix = parents
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                prefix = (*parents, child.name)
                names.add(".".join(prefix))
            visit(child, prefix)

    visit(ast.parse(source), ())
    return names


def changed_symbols(before, after):
    """Use AST identities for positive impact only. Ignore offsets, keep decorators and defaults."""

    def symbols(source):
        found = {}

        def visit(node, parents):
            for child in ast.iter_child_nodes(node):
                if isinstance(
                    child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
                ):
                    name = ".".join((*parents, child.name))
                    found.setdefault(name, []).append(
                        ast.dump(child, include_attributes=False)
                    )
                    visit(child, (*parents, child.name))
                else:
                    visit(child, parents)

        visit(ast.parse(source, type_comments=True), ())
        return found

    a, b = symbols(before), symbols(after)
    return sorted(n for n in a.keys() | b.keys() if a.get(n) != b.get(n))


def dependency_paths(contracts, seeds):
    """One deterministic shortest supporting path to each affected consumer."""
    reverse = {key: [] for key in contracts}
    for key, item in contracts.items():
        for source in item["requires"]:
            reverse[source].append(key)
    paths = {key: [key] for key in sorted(seeds)}
    queue = deque(paths)
    while queue:
        source = queue.popleft()
        for consumer in sorted(reverse[source]):
            if consumer not in paths:
                paths[consumer] = [*paths[source], consumer]
                queue.append(consumer)
    return paths


def decorative_radius(css):
    # Match the complete previously inspected leaf rule. Any other byte change
    # remains in the digest, including a second rule or a change to its selector.
    pattern = r"(?<=\})\.brand-icon\{width:41px;height:41px;border-radius:(?:[0-9]|1[0-9]|20)px;background:#14b8a6;display:grid;place-items:center;color:white;font-size:25px\}"
    matches = list(re.finditer(pattern, css))
    if len(matches) != 1:
        return None
    match = matches[0]
    return fingerprint(
        css[: match.start()] + ".brand-icon{DG_DECORATIVE_RADIUS}" + css[match.end() :]
    )


def report_for(report, policy, rows, previous, read, *, graph_verified):
    spec = policy["governance_shadow"]
    contracts = catalogue(policy, rows)
    base, head = report["base"], report["revision"]
    changed = report["changed"]
    source_symbols, unknown_paths, seeds = {}, set(), set()
    governance = sorted(p for p in changed if is_governance(p))
    cosmetic = spec["decorative_leaf"]
    css = cosmetic["path"]

    # The proof covers the entire known front-end source tree, including
    # dynamic consumers, plus the complete stylesheet except the one value.
    def frontend_digest(tree):
        return fingerprint(
            {p: v for p, v in tree.items() if p.startswith("frontend/") and p != css}
        )

    read = lru_cache(maxsize=None)(read)

    def canonical_css(revision, tree):
        if css in tree and frontend_digest(tree) == cosmetic["frontend_digest"]:
            value = decorative_radius(read(revision, css))
            if value == cosmetic["stylesheet_digest"]:
                return value
        return None

    cosmetic_only = (
        changed == [css]
        and canonical_css(base, previous) is not None
        and canonical_css(head, rows) is not None
        and graph_verified
    )
    for key, contract in contracts.items():
        if contract.get("symbol"):
            path = contract["source"]
            if contract["symbol"] not in symbol_names(read(head, path)):
                raise ValueError("unresolved contract symbol: " + key)
    for path in changed:
        if path.endswith(".py") and path in previous and path in rows:
            try:
                source_symbols[path] = changed_symbols(
                    read(base, path), read(head, path)
                )
            except (SyntaxError, UnicodeError, ValueError):
                unknown_paths.add(path)
        for key, contract in contracts.items():
            if contract["source"] != path:
                continue
            symbol = contract.get("symbol")
            if (
                symbol is None
                or path not in source_symbols
                or symbol in source_symbols[path]
            ):
                seeds.add(key)
    paths = dependency_paths(contracts, seeds)
    covered = {p for group in report["groups"] for p in group["dependencies"]}
    docs = {g["document"] for g in report["groups"]}
    history = {
        p
        for p in rows.keys() | previous.keys()
        if any(fnmatch.fnmatchcase(p, pattern) for pattern in policy["historical"])
    }
    file_classes = {}
    for item in report["files"]:
        path = item["path"]
        if path in docs:
            category = "active-authority"
        elif path == "stages/REQUIREMENTS_MATRIX.md":
            category = "active-requirements-with-history"
        elif path in PROGRESS:
            category = "delivery-record"
        elif path in history:
            category = "historical-record"
        elif item["generation"] == "GENERATED":
            category = "generated-index"
        else:
            continue
        file_classes[path] = {
            "class": category,
            "blob": item["blob"],
            "replacement": item["replacement"],
            "state": item["state"],
        }
    unknown_paths.update(
        p
        for p in changed
        if p not in covered | docs | PROGRESS | history
        and not p.startswith("graphify-out/")
    )
    # Deletions/renames, executable source and shared configuration can have
    # consumers absent from bounded static evidence. Never infer independence.
    code_change = any(
        p not in docs | PROGRESS | history and not p.startswith("graphify-out/")
        for p in changed
    )
    controls = {
        p: rows.get(p)
        for p in sorted(rows)
        if is_governance(p) and p != "stages/DOCUMENT_REVIEWS.json"
    }
    leads = {
        item["id"]: item["via"]
        for item in report.get("graph_impact", {}).get("possible_impacts", [])
    }
    groups = []
    for group in report["groups"]:
        gid = group["id"]
        relevant = {
            k: chain for k, chain in paths.items() if gid in contracts[k]["groups"]
        }
        direct = sorted(
            set(group["impacted_by_diff"]) | ({group["document"]} & set(changed))
        )
        state = "UNAFFECTED"
        reasons = []
        if governance:
            reasons.append("POLICY_MIGRATION_REQUIRED")
        if relevant or direct:
            state = "IMPACTED"
        if cosmetic_only:
            state = "IMPACTED" if gid in cosmetic["review_groups"] else "UNAFFECTED"
        elif (
            not graph_verified
            or unknown_paths
            or governance
            or gid in leads
            or (code_change and state != "IMPACTED")
            or history.intersection(changed)
        ):
            state = "UNKNOWN" if state != "IMPACTED" else state
            reasons.append("IMPACT_UNKNOWN")
        if not graph_verified:
            reasons.append("GRAPH_INDEX_STALE")
        if group["state"] != "CURRENT":
            reasons.append(
                "REVIEW_STALE" if group["state"] == "STALE" else "REVIEW_REQUIRED"
            )
        group_paths = set(group["dependencies"])
        for k in contracts:
            if gid in contracts[k]["groups"]:
                group_paths.update(
                    contracts[parent]["source"]
                    for parent in dependency_ancestors(contracts, k)
                )
        scope = {p: rows[p] for p in sorted(group_paths) if p in rows}
        if gid not in cosmetic["review_groups"] and css in scope:
            value = canonical_css(head, rows)
            if value:
                scope[css] = value
        groups.append(
            {
                "group": gid,
                "document": group["document"],
                "class": spec["document_classes"][gid],
                "graph_leads": leads.get(gid, []),
                "impact": state,
                "changed_sources": direct,
                "affected_contracts": relevant,
                "reason_codes": sorted(set(reasons)),
                "legacy_state": group["state"],
                "scope_digest": fingerprint(
                    [VERSION, controls, gid, rows[group["document"]], scope]
                ),
                "authorized_reviewer_required": bool(reasons or state != "UNAFFECTED"),
            }
        )
    result = {
        "mode": "shadow",
        "policy_version": VERSION,
        "policy_digest": fingerprint([VERSION, controls]),
        "base": base,
        "head": head,
        "source_symbols": source_symbols,
        "governance_changes": governance,
        "unresolved_sources": sorted(unknown_paths),
        "groups": groups,
        "file_classes": file_classes,
        "changed_paths": changed,
        "legacy_errors": list(report["errors"]),
        "graph_verified": graph_verified,
        "decorative_proof": cosmetic_only,
        "required_actions": ACTIONS,
        "review_provenance": "UNVERIFIED",
        "release_authorized": False,
    }
    result["operational_shadow"] = operational_review_plan(report, result)
    return result


def operational_review_plan(legacy, shadow):
    """Explain proposed operational review routes; never authorize or alter legacy."""
    by_id = {g["id"]: g for g in legacy["groups"]}
    review_errors = {"critical document requires review: " + gid for gid in by_id}
    nonreview_errors = sorted(set(legacy["errors"]) - review_errors)
    migration = bool(shadow["governance_changes"])
    impact = legacy.get("graph_impact", {})
    coverage = bool(
        legacy.get("unmapped_changed_source") or impact.get("truncated")
        or impact.get("missing_module_pages") or impact.get("possible_impacts")
    ) and not legacy.get("coverage_reviewed")
    protected = sorted(item["path"] for item in legacy.get("protected_review", [])
                       if not item.get("reviewed"))
    requirements = []
    for item in sorted(shadow["groups"], key=lambda row: row["group"]):
        gid = item["group"]
        group = by_id[gid]
        reasons = set(item["reason_codes"])
        tests = sorted(set(group.get("tests", [])))
        if not shadow["graph_verified"]:
            route = "BLOCKED_GRAPH_INDEX"
        elif shadow["unresolved_sources"] or item["impact"] == "UNKNOWN" or "IMPACT_UNKNOWN" in reasons:
            route = "BLOCKED_IMPACT_REVIEW"
        elif migration:
            route = "OWNER_POLICY_MIGRATION_REQUIRED"
        elif nonreview_errors or coverage or protected:
            route = "BLOCKED_REQUIRED_EVIDENCE"
        elif item["impact"] == "UNAFFECTED" and (
            not reasons or shadow["decorative_proof"]
        ):
            route = "REUSE_SCOPE_REVIEW_CANDIDATE"
        elif (
            shadow["decorative_proof"] and item["impact"] == "IMPACTED"
            and item["class"] not in ("safety", "governance") and tests
        ):
            route = "AUTO_VALIDATE_DECORATIVE_CANDIDATE"
        else:
            route = "OWNER_SCOPE_REVIEW_REQUIRED"
        requirements.append({
            "group": gid, "route": route, "scope_digest": item["scope_digest"],
            "source_fingerprint": group["source_fingerprint"],
            "document_blob": group["document_blob"],
            "required_tests": tests, "legacy_state": group["state"],
            "reason_codes": sorted(reasons), "evidence_digest": None,
            "review_accepted": False,
        })
    return {
        "mode": "shadow-only", "policy_digest": shadow["policy_digest"],
        "policy_migration_required": migration,
        "nonreview_errors": nonreview_errors,
        "coverage_review_required": coverage,
        "protected_review_required": protected,
        "requirements": requirements,
        "independent_research_unchanged": True,
        "operational_authorized": False, "release_authorized": False,
    }


def dependency_ancestors(contracts, start):
    seen = {start}
    queue = deque([start])
    while queue:
        for parent in contracts[queue.popleft()]["requires"]:
            if parent not in seen:
                seen.add(parent)
                queue.append(parent)
    return sorted(seen)


def graph_integrity(index, revision, status):
    if status != "fresh" or index is None:
        return False
    meta = json.loads((index / "metadata.json").read_text())
    files = manifest(revision)
    expected_modules = {hashlib.sha256(p.encode()).hexdigest()[:16] for p in files}
    return (
        meta.get("manifest_version") == 1
        and meta.get("graphify_upstream_sha") == UPSTREAM_SHA
        and meta.get("graphify_version") == "0.9.123"
        and meta.get("source_files") == len(files)
        and fingerprint(manifest(meta["source_sha"])) == meta["source_fingerprint"]
        and {p.stem for p in (index / "modules").glob("*.md")} == expected_modules
        and {p.stem for p in (index / "queries").glob("*.md")} == set(TOPICS)
        and meta.get("derived_pages_sha256") == fingerprint(page_hashes(index))
    )
