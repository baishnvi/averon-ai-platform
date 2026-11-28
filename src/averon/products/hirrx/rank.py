"""Ranking for Hirrx Match."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from averon.products.hirrx.embed import embed_texts
from averon.products.hirrx.extract import JobProfile, ResumeProfile


@dataclass(frozen=True)
class RankedCandidate:
    resume_id: str
    name: str
    score: float
    explanation: str
    cohort: str = ""
    metadata: dict[str, object] = field(default_factory=dict)


def _cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=False))


def _gap_penalty(gaps: list[dict[str, Any]]) -> float:
    penalty = 0.0
    for g in gaps:
        reason = str(g.get("reason", ""))
        months = int(g.get("months", 0))
        if reason in {"maternity", "illness", "caregiving"}:
            continue
        if reason == "unexplained":
            penalty += 0.02 * months
    return min(penalty, 0.2)


def rank_resumes(
    job: JobProfile,
    resumes: list[ResumeProfile],
    top_k: int | None = None,
) -> list[RankedCandidate]:
    job_vec = embed_texts([job.text])[0]
    resume_vecs = embed_texts([r.text for r in resumes])
    scored: list[RankedCandidate] = []
    for r, rv in zip(resumes, resume_vecs, strict=False):
        specialty_match = 1.0 if r.specialty == job.specialty else 0.0
        if job.min_experience > 0:
            exp_score = min(1.0, r.years_experience / job.min_experience)
        else:
            exp_score = 1.0
        if r.years_experience < job.min_experience:
            exp_score *= 0.5
        sim = _cosine(rv, job_vec)
        # normalise cosine from [-1,1] to [0,1]
        sim_norm = (sim + 1.0) / 2.0
        penalty = _gap_penalty(r.employment_gaps)
        score = 0.4 * specialty_match + 0.2 * exp_score + 0.4 * sim_norm - penalty
        score = max(0.0, min(1.0, score))
        explanation = (
            f"specialty_match={specialty_match:.2f}, "
            f"experience={r.years_experience}y (req {job.min_experience}), "
            f"similarity={sim_norm:.2f}, gap_penalty={penalty:.2f}."
        )
        scored.append(
            RankedCandidate(
                resume_id=r.resume_id,
                name=r.name,
                score=round(score, 4),
                explanation=explanation,
                cohort=r.cohort,
                metadata={"college_tier": r.college_tier},
            )
        )
    scored.sort(key=lambda x: x.score, reverse=True)
    if top_k is not None:
        scored = scored[:top_k]
    return scored