"""Structured extraction from resumes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ResumeProfile:
    resume_id: str
    name: str
    specialty: str
    years_experience: int
    college: str
    college_tier: str
    employment_gaps: list[dict[str, Any]] = field(default_factory=list)
    cohort: str = ""
    text: str = ""


@dataclass(frozen=True)
class JobProfile:
    job_id: str
    specialty: str
    min_experience: int
    location: str
    description: str
    text: str = ""


def extract_resume(raw: dict[str, Any]) -> ResumeProfile:
    return ResumeProfile(
        resume_id=raw["resume_id"],
        name=raw["name"],
        specialty=raw["specialty"],
        years_experience=int(raw["years_experience"]),
        college=raw["college"],
        college_tier=raw["college_tier"],
        employment_gaps=list(raw.get("employment_gaps", [])),
        cohort=raw.get("cohort", ""),
        text=raw["text"],
    )


def extract_job(raw: dict[str, Any]) -> JobProfile:
    return JobProfile(
        job_id=raw["job_id"],
        specialty=raw["specialty"],
        min_experience=int(raw["min_experience"]),
        location=raw["location"],
        description=raw["description"],
        text=raw["text"],
    )