"""Candidate adoption-priority policy. Pure, read-only; not yet mounted.

Callers must obtain current care facts, staff-approved adoption eligibility and
a verified model prediction on the server. Never trust client-provided facts.
"""
import math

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
