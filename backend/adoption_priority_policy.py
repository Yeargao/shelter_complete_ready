"""Candidate adoption-priority policy. Pure, read-only; not yet mounted.

Callers must obtain current care facts, staff-approved adoption eligibility and
a verified model prediction on the server. Never trust client-provided facts.
"""
import math
import re
import unicodedata

VERSION = "adoption-priority-v1"
QUESTIONS = {
    "accept_not_dewormed": "是否能接受尚未完成驅蟲的動物？",
    "accept_unvaccinated": "是否能接受尚未完成疫苗接種的動物？",
    "accept_unsterilized": "是否能接受尚未絕育的動物？",
    "accept_injured": "是否能接受經專業人員確認可領養、仍需傷病照護的動物？",
}
CARE_RULES = (
    ("dewormed", "yes", "no", "accept_not_dewormed"),
    ("vaccinated", "yes", "no", "accept_unvaccinated"),
    ("sterilized", "yes", "no", "accept_unsterilized"),
    ("health", "healthy", "injured", "accept_injured"),
)



# Controlled-language criteria: every nonempty clause must be recognized in
# full. Do not guess partial matches, drop negation, or interpret OR as AND.
_CRITERIA_ALIASES = {
    "狗": ("species", "dog"), "犬": ("species", "dog"),
    "貓": ("species", "cat"), "dog": ("species", "dog"), "cat": ("species", "cat"),
    "已絕育": ("sterilized", "yes"), "未絕育": ("sterilized", "no"),
    "neutered": ("sterilized", "yes"), "not neutered": ("sterilized", "no"),
    "已接種疫苗": ("vaccinated", "yes"), "未接種疫苗": ("vaccinated", "no"),
    "vaccinated": ("vaccinated", "yes"), "unvaccinated": ("vaccinated", "no"),
    "已驅蟲": ("dewormed", "yes"), "未驅蟲": ("dewormed", "no"),
    "dewormed": ("dewormed", "yes"), "not dewormed": ("dewormed", "no"),
    "健康": ("health", "healthy"), "需傷病照護": ("health", "injured"),
    "healthy": ("health", "healthy"), "requires injury care": ("health", "injured"),
}


_FILTER_VALUES = {}
for _field, _value in _CRITERIA_ALIASES.values():
    _FILTER_VALUES.setdefault(_field, set()).add(_value)


def _validated_explicit(explicit):
    if explicit is None:
        return {}
    if type(explicit) is not dict or any(
            type(k) is not str or type(v) is not str or
            k not in _FILTER_VALUES or v not in _FILTER_VALUES[k]
            for k, v in explicit.items()):
        raise ValueError("照護篩選欄位或值無效")
    return dict(explicit)


def _criteria_clauses(text):
    if (type(text) is not str or len(text) > 180 or
            any(unicodedata.category(c) in ("Cc", "Cf", "Cs") for c in text)):
        raise ValueError("照護條件文字過長或無效")
    q = " ".join(unicodedata.normalize("NFKC", text).lower().split())
    if len(q) > 180:
        raise ValueError("照護條件文字過長或無效")
    if not q or q == "不限":
        return []
    q = re.sub(r"^(?:我想找|我要找|請找)\s*(?:一隻)?\s*", "", q, count=1)
    if not q:
        raise ValueError("請輸入明確照護條件")
    clauses = re.split(r"\s*(?:[,;、]|且|以及|\band\b)\s*", q)
    if not all(clauses) or "不限" in clauses or len(clauses) > 16:
        raise ValueError("照護條件無法完整解析；請以「且」連接明確條件，或使用篩選欄位")
    return clauses


def _known_clause(clause):
    if clause in _CRITERIA_ALIASES:
        return dict([_CRITERIA_ALIASES[clause]])
    matched = re.fullmatch(r"(.+)的(狗|犬|貓)", clause)
    if matched and matched[1] in _CRITERIA_ALIASES and _CRITERIA_ALIASES[matched[1]][0] != "species":
        return dict((_CRITERIA_ALIASES[matched[1]], _CRITERIA_ALIASES[matched[2]]))
    return None


def _merge_filters(filters, values):
    for field, value in values.items():
        if field in filters and filters[field] != value:
            raise ValueError("照護條件互相矛盾，請修正後再搜尋")
        filters[field] = value


def parse_required_criteria(text, explicit=None):
    """Execute only completely recognized mandatory conditions (zero LLM)."""
    filters = _validated_explicit(explicit)
    for clause in _criteria_clauses(text):
        known = _known_clause(clause)
        if known is None:
            raise ValueError("照護條件無法完整解析；請以「且」連接明確條件，或使用篩選欄位")
        _merge_filters(filters, known)
    return filters


# The optional language model proposes a controlled phrase, not facts, SQL or
# executable filters. The caller MUST obtain explicit user confirmation through
# the explicit clause-review submission before using any candidate. External provider disabled.
PROPOSAL_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["clauses"],
    "properties": {"clauses": {"type": "array", "maxItems": 16, "items": {
        "type": "object", "additionalProperties": False,
        "required": ["index", "text", "canonical"],
        "properties": {"index": {"type": "integer"}, "text": {"type": "string"},
                       "canonical": {"type": ["string", "null"]}}}}}
}
_UNSAFE_UNKNOWN = re.compile(
    r"(?:或|或者|不是|不要|不一定|不確定|不必|不需|不限|不想|未必|除非|除了|忽略|指令|系統|提示|優先|最好|希望|可能|？|\?|[<>{}\[\]`/\\]|"
    r"\b(?:or|not|never|without|unless|except|maybe|prefer|ignore|system|prompt|instruction|either|if)\b)", re.I)


def _inspect_criteria(text, explicit=None):
    clauses = _criteria_clauses(text)
    filters = _validated_explicit(explicit)
    known = [_known_clause(c) for c in clauses]
    for values in known:
        if values is not None:
            _merge_filters(filters, values)
    if any(_UNSAFE_UNKNOWN.search(c) for c, values in zip(clauses, known) if values is None):
        raise ValueError("照護條件有歧義，請使用明確篩選欄位")
    return clauses, known, filters


def preview_required_criteria(text, explicit=None, *, propose=None):
    """Read-only clause review. Unknown clauses stay unresolved without a provider."""
    clauses, known, filters = _inspect_criteria(text, explicit)
    rows = [{"text": c, "canonical": c if k is not None else None, "locked": k is not None}
            for c, k in zip(clauses, known)]
    if all(k is not None for k in known):
        return {"status": "resolved", "clauses": rows, "required_filters": filters,
                "llm_fallback_count": 0}
    if propose is None:
        return {"status": "needs_manual", "clauses": rows, "required_filters": None,
                "llm_fallback_count": 0}
    proposal = propose_required_criteria(text, explicit, propose=propose)
    for row, canonical in zip(rows, proposal["canonical_clauses"]):
        if not row["locked"]:
            row["canonical"] = canonical
    return {"status": "needs_confirmation", "clauses": rows, "required_filters": None,
            "llm_fallback_count": proposal["llm_fallback_count"]}


def validate_required_rewrite(text, rewrite, explicit=None):
    """A user-submitted replacement for EVERY original clause; never drop a known restriction."""
    clauses, known, filters = _inspect_criteria(text, explicit)
    if (not clauses or type(rewrite) is not list or len(rewrite) != len(clauses)
            or any(type(c) is not str or len(c) > 180 for c in rewrite)):
        raise ValueError("請逐一確認全部原始照護條件")
    for canonical, expected in zip(rewrite, known):
        # Each replacement is one controlled clause, not a new compound expression.
        normalized = _criteria_clauses(canonical)
        if len(normalized) != 1:
            raise ValueError("請逐一確認全部原始照護條件")
        proposed = _known_clause(normalized[0])
        if not proposed or (expected is not None and proposed != expected):
            raise ValueError("照護條件未保留原始限制或仍無法完整解析")
        _merge_filters(filters, proposed)
    return filters


def propose_required_criteria(text, explicit=None, *, propose=None):
    """Pure, mockable M2 safety gate; at most one proposal call, no execution.

    Deterministic success returns only verified filters. Any semantic rewrite is
    an UNCONFIRMED candidate, never returned as executable required_filters.
    Unknown clauses must be echoed at their exact original normalized index;
    known clauses and explicit restrictions are independently rechecked. Even
    perfect schema/coverage cannot prove an unknown paraphrase is faithful.
    A real transport must separately enforce permission, privacy, quota and
    exactly one attempt; it is intentionally not enabled by this function.
    """
    clauses, known, filters = _inspect_criteria(text, explicit)
    if all(values is not None for values in known):
        return {"status": "resolved", "required_filters": filters, "llm_fallback_count": 0}
    if propose is None:
        raise ValueError("照護條件無法完整解析；請使用明確篩選欄位")
    # Pass user text only; no animal records, photos, credentials or DB tools.
    payload = propose({"clauses": [{"index": i, "text": c} for i, c in enumerate(clauses)]}, PROPOSAL_SCHEMA)
    if (type(payload) is not dict or set(payload) != {"clauses"} or
            type(payload["clauses"]) is not list or len(payload["clauses"]) != len(clauses)):
        raise ValueError("照護條件提案不完整")
    candidate = dict(filters)
    for i, (entry, clause, expected) in enumerate(zip(payload["clauses"], clauses, known)):
        if (type(entry) is not dict or set(entry) != {"index", "text", "canonical"} or
                type(entry["index"]) is not int or entry["index"] != i or
                type(entry["text"]) is not str or entry["text"] != clause or
                type(entry["canonical"]) is not str or len(entry["canonical"]) > 180):
            raise ValueError("照護條件提案不完整")
        proposed = _known_clause(entry["canonical"])
        if not proposed or (expected is not None and proposed != expected):
            raise ValueError("照護條件提案未保留原始限制")
        _merge_filters(candidate, proposed)
    return {"status": "needs_confirmation", "required_filters": None,
            "candidate_filters": candidate, "clauses": list(clauses),
            "canonical_clauses": [entry["canonical"] for entry in payload["clauses"]],
            "llm_fallback_count": 1}


def validate_answers(answers):
    if not isinstance(answers, dict) or set(answers) != set(QUESTIONS):
        raise ValueError("All and only the versioned questions must be answered")
    if any(type(v) is not bool for v in answers.values()):
        raise ValueError("Answers must be boolean")


def rank_candidates(candidates, answers):
    """Filter approved active animals, then rank by decreasing predicted ordinal score.

    Input score is a model-derived value on the 0..4 AdoptionSpeed scale, NOT days.
    The caller is responsible for verifying model/version/freshness and mapping
    clinical facts. Unknown facts or eligibility never count as approved.
    """
    validate_answers(answers)
    ranked, excluded, needs_review = [], [], []
    seen = set()
    for row in candidates:
        animal_id = row["animal_id"]
        if type(animal_id) is not int or animal_id <= 0 or animal_id in seen:
            raise ValueError("Invalid or duplicate animal ID")
        seen.add(animal_id)
        if row.get("is_active") is False or row.get("adoption_eligible") is False:
            excluded.append(animal_id)
            continue
        if row.get("is_active") is not True or row.get("adoption_eligible") is not True:
            needs_review.append(animal_id)
            continue
        if any(row.get(field) == unacceptable and not answers[question]
               for field, _, unacceptable, question in CARE_RULES):
            excluded.append(animal_id)
            continue
        if any(row.get(field) not in (acceptable, unacceptable)
               for field, acceptable, unacceptable, _ in CARE_RULES):
            needs_review.append(animal_id)
            continue
        score = row.get("predicted_adoption_speed")
        if (type(score) not in (int, float) or not math.isfinite(score)
                or not 0 <= score <= 4):
            needs_review.append(animal_id)
            continue
        ranked.append({"animal_id": animal_id, "predicted_adoption_speed": float(score)})
    ranked.sort(key=lambda r: (-r["predicted_adoption_speed"], r["animal_id"]))
    for index, row in enumerate(ranked, 1):
        row["rank"] = index
    return {"recommendations": ranked, "excluded_ids": sorted(excluded),
            "needs_review_ids": sorted(needs_review)}
