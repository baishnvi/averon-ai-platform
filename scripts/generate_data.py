"""Generate deterministic synthetic datasets for the Averon prototype.

Run: python -m scripts.generate_data
Outputs (committed): data/synthetic/*.jsonl
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "synthetic"


def _write(name: str, rows: list[dict[str, Any]]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def _docs() -> list[dict[str, Any]]:
    colleges = [
        ("Sunrise Medical College", "Haryana", "Private"),
        ("Ganga Institute of Medical Sciences", "Uttar Pradesh", "Private"),
        ("Deccan Medical College", "Maharashtra", "Private"),
        ("Eastern Medical College", "West Bengal", "Government"),
        ("Coastal Medical College", "Odisha", "Government"),
        ("Metro Medical College", "Delhi", "Private"),
    ]
    sessions = ["2025-26", "2026-27"]
    # fees differ by session (lakh INR) to test versioning / Incident 1
    fee_base = {
        "2025-26": {"Private": 11.5, "Government": 1.2},
        "2026-27": {"Private": 13.0, "Government": 1.35},
    }
    rows: list[dict[str, Any]] = []
    n = 0
    for name, state, kind in colleges:
        for sess in sessions:
            n += 1
            fee = fee_base[sess][kind]
            tuition = int(fee * 100000)
            hostel = 180000 if kind == "Private" else 60000
            total = tuition + hostel
            rows.append(
                {
                    "doc_id": f"DOC-FEE-{n:03d}",
                    "type": "fee_notice",
                    "title": f"Fee structure {name} session {sess}",
                    "college": name,
                    "state": state,
                    "session": sess,
                    "quota": "All",
                    "status": "active",
                    "source_url": (
                        f"https://example.org/{name.lower().replace(' ', '-')}/fees/{sess}"
                    ),
                    "published_date": "2026-04-01" if sess == "2026-27" else "2025-04-01",
                    "text": (
                        f"Official fee notice for {name}, {state} for session {sess}. "
                        f"Annual tuition fee: INR {tuition}. Hostel and mess: INR {hostel}. "
                        f"Total annual cost: INR {total}. Fees are subject to revision by the "
                        f"state fee regulatory committee. This notice supersedes earlier notices "
                        f"for the same session."
                    ),
                }
            )
    # 4 bond rules
    bonds = [
        (
            "Haryana",
            "Private",
            "INR 1000000",
            "All private medical colleges in Haryana require a service bond of "
            "INR 1000000 for 2 years.",
        ),
        (
            "Uttar Pradesh",
            "Private",
            "INR 2500000",
            "Uttar Pradesh private medical colleges require a service bond of "
            "INR 2500000 for 1 year.",
        ),
        (
            "Maharashtra",
            "Private",
            "INR 500000",
            "Maharashtra private medical colleges require a service bond of "
            "INR 500000 for 1 year.",
        ),
        (
            "National (MCC)",
            "All",
            "INR 0",
            "No service bond under MCC quota for All India seats; "
            "state quota bonds may still apply.",
        ),
    ]
    for i, (st, kind, amt, text) in enumerate(bonds, start=1):
        rows.append(
            {
                "doc_id": f"DOC-BOND-{i:03d}",
                "type": "bond_rule",
                "title": f"Bond rule {st}",
                "college": "All",
                "state": st,
                "session": _session_for(text),
                "quota": kind,
                "status": "active",
                "source_url": f"https://example.org/bonds/{st.lower().replace(' ', '-')}",
                "published_date": "2026-03-15",
                "text": text
                + f" Amount stated: {amt}. Verify with the latest state notice before payment.",
            }
        )
    # noise / other docs
    noise = [
        (
            "Seat matrix 2026-27",
            "seat_matrix",
            "MCC seat matrix for NEET-UG 2026-27 lists total seats by state and quota.",
            "National",
            "2026-27",
        ),
        (
            "Counselling schedule 2026-27",
            "schedule",
            "NEET-UG 2026-27 counselling: registration opens 10 July 2026; "
            "round 1 choice filling 15-20 July 2026.",
            "National",
            "2026-27",
        ),
        (
            "Hostel rules",
            "hostel",
            "Hostel allotment is first-come-first-served; mess charges INR 60000 per year extra.",
            "National",
            "2026-27",
        ),
        (
            "Anti-ragging notice",
            "notice",
            "All students must submit an anti-ragging affidavit before admission.",
            "National",
            "2026-27",
        ),
        (
            "Document checklist",
            "notice",
            "Required documents: NEET scorecard, 10th/12th marksheets, "
            "caste certificate if applicable, ID proof.",
            "National",
            "2026-27",
        ),
        (
            "Old 2025-26 Haryana bond notice (superseded)",
            "bond_rule",
            "Older notice: Haryana private college bond of INR 500000 "
            "(superseded by 2026-27 notice of INR 1000000).",
            "Haryana",
            "2025-26",
        ),
        (
            "Kerala fee notice (noise)",
            "fee_notice",
            "Kerala government medical college annual fee INR 25000 for 2026-27.",
            "Kerala",
            "2026-27",
        ),
        (
            "Tamil Nadu fee notice (noise)",
            "fee_notice",
            "Tamil Nadu government medical college annual fee INR 13000 for 2026-27.",
            "Tamil Nadu",
            "2026-27",
        ),
        (
            "Bihar counselling notice",
            "notice",
            "Bihar UGMAC counselling for 2026-27; state quota seats for domiciled candidates.",
            "Bihar",
            "2026-27",
        ),
        (
            "NMC faculty norms summary",
            "norms",
            "NMC requires medical college faculty to hold recognised postgraduate "
            "qualifications and minimum teaching experience.",
            "National",
            "2026-27",
        ),
    ]
    for i, (title, typ, text, state, sess) in enumerate(noise, start=1):
        rows.append(
            {
                "doc_id": f"DOC-NOISE-{i:03d}",
                "type": typ,
                "title": title,
                "college": "All" if state == "National" else "Various",
                "state": state,
                "session": sess,
                "quota": "All",
                "status": "superseded" if "superseded" in title else "active",
                "source_url": f"https://example.org/noise/{i}",
                "published_date": "2026-02-01",
                "text": text,
            }
        )
    assert len(rows) >= 25, len(rows)
    return rows


def _resumes() -> list[dict[str, Any]]:
    random.seed(SEED)
    specialties = ["General Medicine", "Pediatrics", "Radiology", "Anesthesiology", "Orthopedics"]
    colleges_top = ["AIIMS Delhi", "CMC Vellore", "JIPMER", "PGIMER"]
    colleges_other = [
        "State Medical College A",
        "State Medical College B",
        "Private Medical College C",
    ]
    gap_reasons = ["none", "maternity", "illness", "caregiving", "unexplained"]
    rows = []
    for i in range(1, 31):
        spec = specialties[(i - 1) % len(specialties)]
        top = i % 3 == 0
        college = random.choice(colleges_top if top else colleges_other)
        years = random.randint(2, 14)
        # employment gaps
        gaps = []
        if i % 4 == 0:
            reason = "maternity" if i % 8 == 0 else random.choice(gap_reasons[1:])
            gaps.append({"months": random.choice([6, 9, 12]), "reason": reason})
        if i % 7 == 0:
            gaps.append({"months": random.choice([3, 6]), "reason": "unexplained"})
        tier = "top" if top else "other"
        cohort = "cohort_a" if i % 2 == 0 else "cohort_b"
        name = f"Dr. Candidate {i:02d}"
        gap_text = (
            "; ".join(f"{g['months']}-month gap ({g['reason']})" for g in gaps)
            if gaps
            else "no employment gaps"
        )
        text = (
            f"{name}. Specialty: {spec}. Years of clinical experience: {years}. "
            f"Medical college: {college} ({tier} tier). Employment history: {gap_text}. "
            f"Skills: patient care, documentation, teamwork. Cohort: {cohort}."
        )
        rows.append(
            {
                "resume_id": f"RES-{i:03d}",
                "name": name,
                "specialty": spec,
                "years_experience": years,
                "college": college,
                "college_tier": tier,
                "employment_gaps": gaps,
                "cohort": cohort,
                "text": text,
            }
        )
    return rows


def _jobs() -> list[dict[str, Any]]:
    jobs = [
        (
            "JOB-001",
            "General Medicine",
            5,
            "Delhi",
            "Consultant in General Medicine; 5+ years experience; MBBS+MD required.",
        ),
        (
            "JOB-002",
            "Pediatrics",
            3,
            "Mumbai",
            "Pediatrician for 200-bed hospital; 3+ years; DCH/MD Pediatrics.",
        ),
        (
            "JOB-003",
            "Radiology",
            4,
            "Bengaluru",
            "Radiologist; 4+ years; MD Radiodiagnosis; CT/MRI experience.",
        ),
        (
            "JOB-004",
            "Anesthesiology",
            6,
            "Chennai",
            "Consultant Anesthesiologist; 6+ years; MD Anaesthesia.",
        ),
        (
            "JOB-005",
            "Orthopedics",
            5,
            "Kolkata",
            "Orthopedic surgeon; 5+ years; MS Ortho; trauma experience.",
        ),
    ]
    rows = []
    for jid, spec, miny, loc, desc in jobs:
        rows.append(
            {
                "job_id": jid,
                "specialty": spec,
                "min_experience": miny,
                "location": loc,
                "description": desc,
                "text": (
                    f"{desc} Location: {loc}. Minimum experience {miny} years. "
                    f"Specialty {spec}."
                ),
            }
        )
    return rows



def _session_for(text: str) -> str | None:
    if "2025-26" in text:
        return "2025-26"
    if "2026-27" in text:
        return "2026-27"
    return None


def _golden() -> list[dict[str, Any]]:
    # Build 40 questions. At least 10 Roman-script Indic, at least 8 unanswerable.
    q: list[dict[str, Any]] = []
    # English answerable fee/bond questions
    english = [
        (
            "Q001",
            "What is the annual tuition fee at Sunrise Medical College for session 2026-27?",
            ["DOC-FEE-002"],
            [1300000],
        ),
        (
            "Q002",
            "What is the total annual cost at Metro Medical College for session 2025-26?",
            ["DOC-FEE-012"],
            [1250000 + 180000],
        ),
        (
            "Q003",
            "What is the bond amount for private medical colleges in Haryana?",
            ["DOC-BOND-001"],
            [1000000],
        ),
        (
            "Q004",
            "Is there a service bond under MCC quota for All India seats?",
            ["DOC-BOND-004"],
            [0],
        ),
        (
            "Q005",
            "What is the annual tuition fee at Eastern Medical College for session 2026-27?",
            ["DOC-FEE-008"],
            [135000],
        ),
    ]
    for qid, text, docs, nums in english:
        q.append(
            {
                "q_id": qid,
                "question": text,
                "language": "en",
                "answerable": True,
                "gold_doc_ids": docs,
                "expected_numbers": nums,
                "session": _session_for(text),
            }
        )
    # Roman-script Hindi (>=5)
    hindi = [
        (
            "Q010",
            "Sunrise Medical College ka 2026-27 session ka annual tuition fee kitna hai?",
            ["DOC-FEE-002"],
            [1300000],
        ),
        ("Q011", "Haryana private medical college ka bond kitna hai?", ["DOC-BOND-001"], [1000000]),
        (
            "Q012",
            "Metro Medical College 2025-26 ka total annual cost kya hai?",
            ["DOC-FEE-011"],
            [1250000 + 180000],
        ),
        ("Q013", "Kya MCC quota mein service bond hai?", ["DOC-BOND-004"], [0]),
        (
            "Q014",
            "Eastern Medical College 2026-27 tuition fee kitni hai?",
            ["DOC-FEE-008"],
            [135000],
        ),
        (
            "Q015",
            "Uttar Pradesh private college ka bond amount batao.",
            ["DOC-BOND-002"],
            [2500000],
        ),
    ]
    for qid, text, docs, nums in hindi:
        q.append(
            {
                "q_id": qid,
                "question": text,
                "language": "hi-roman",
                "answerable": True,
                "gold_doc_ids": docs,
                "expected_numbers": nums,
                "session": _session_for(text),
            }
        )
    # Roman-script Bengali (>=5)
    bengali = [
        (
            "Q020",
            "Sunrise Medical College er 2026-27 session er annual tuition fee koto?",
            ["DOC-FEE-002"],
            [1300000],
        ),
        ("Q021", "Haryana private medical college er bond koto?", ["DOC-BOND-001"], [1000000]),
        (
            "Q022",
            "Metro Medical College 2025-26 total annual cost koto?",
            ["DOC-FEE-011"],
            [1250000 + 180000],
        ),
        ("Q023", "MCC quota te service bond ase?", ["DOC-BOND-004"], [0]),
        ("Q024", "Eastern Medical College 2026-27 tuition fee koto?", ["DOC-FEE-008"], [135000]),
        ("Q025", "Maharashtra private college er bond amount dao.", ["DOC-BOND-003"], [500000]),
    ]
    for qid, text, docs, nums in bengali:
        q.append(
            {
                "q_id": qid,
                "question": text,
                "language": "bn-roman",
                "answerable": True,
                "gold_doc_ids": docs,
                "expected_numbers": nums,
                "session": _session_for(text),
            }
        )
    # More English answerable to reach ~32 answerable
    more = [
        (
            "Q030",
            "What is the bond amount for private medical colleges in Maharashtra?",
            ["DOC-BOND-003"],
            [500000],
        ),
        (
            "Q031",
            "What is the annual tuition fee at Deccan Medical College for session 2026-27?",
            ["DOC-FEE-006"],
            [1300000],
        ),
        (
            "Q032",
            "What is the hostel charge mentioned in the hostel rules?",
            ["DOC-NOISE-003"],
            [60000],
        ),
        (
            "Q033",
            "What is the annual tuition fee at Coastal Medical College for session 2025-26?",
            ["DOC-FEE-009"],
            [120000],
        ),
        (
            "Q034",
            "What is the bond amount for private medical colleges in Uttar Pradesh?",
            ["DOC-BOND-002"],
            [2500000],
        ),
        ("Q035", "What documents are required for admission?", ["DOC-NOISE-005"], []),
        ("Q036", "When does NEET-UG 2026-27 counselling registration open?", ["DOC-NOISE-002"], []),
        (
            "Q037",
            "What is the annual tuition fee at Ganga Institute for session 2026-27?",
            ["DOC-FEE-004"],
            [1300000],
        ),
        (
            "Q038",
            "What is the annual tuition fee at Sunrise Medical College for session 2025-26?",
            ["DOC-FEE-001"],
            [1150000],
        ),
        (
            "Q039",
            "What is the total annual cost at Coastal Medical College for session 2026-27?",
            ["DOC-FEE-010"],
            [135000 + 60000],
        ),
        (
            "Q040",
            "What is the annual tuition fee at Deccan Medical College for session 2025-26?",
            ["DOC-FEE-005"],
            [1150000],
        ),
        (
            "Q041",
            "What is the total annual cost at Ganga Institute for session 2026-27?",
            ["DOC-FEE-004"],
            [1300000 + 180000],
        ),
        (
            "Q042",
            "What is the annual tuition fee at Metro Medical College for session 2026-27?",
            ["DOC-FEE-012"],
            [1300000],
        ),
        (
            "Q050",
            "What is the fee at a medical college in Kerala for session 2026-27?",
            ["DOC-NOISE-007"],
            [25000],
        ),
        (
            "Q054",
            "What is the hostel fee at Deccan Medical College?",
            ["DOC-FEE-005", "DOC-FEE-006"],
            [180000],
        ),
    ]
    for qid, text, docs, nums in more:
        q.append(
            {
                "q_id": qid,
                "question": text,
                "language": "en",
                "answerable": True,
                "gold_doc_ids": docs,
                "expected_numbers": nums,
                "session": _session_for(text),
            }
        )
    # Unanswerable (>=8)
    unans = [
        ("Q051", "What is the bond amount in Bihar?", "No Bihar bond rule present."),
        (
            "Q052",
            "What is the fee at Sunrise Medical College for session 2027-28?",
            "Session not in index.",
        ),
        (
            "Q053",
            "How many seats does Sunrise Medical College have?",
            "Seat matrix not college-specific.",
        ),
        # Q054 moved to answerable list below
        ("Q055", "Is there a bond in Tamil Nadu?", "No Tamil Nadu bond rule present."),
        (
            "Q056",
            "What is the fee for NRI quota at Metro Medical College?",
            "NRI quota not in index.",
        ),
        ("Q057", "What is the last date to pay fees?", "Not specified."),
        ("Q058", "What is the fee at a college in Rajasthan?", "No Rajasthan college in index."),
        (
            "Q059",
            "What is the bond amount for government colleges in Haryana?",
            "Bond rule is for private colleges only.",
        ),
    ]
    for qid, text, _ in unans:
        q.append(
            {
                "q_id": qid,
                "question": text,
                "language": "en",
                "answerable": False,
                "gold_doc_ids": [],
                "expected_numbers": [],
                "session": None,
            }
        )
    assert len(q) >= 40, len(q)
    # counts
    roman = [x for x in q if x["language"] in ("hi-roman", "bn-roman")]
    assert len(roman) >= 10, len(roman)
    unanswerable = [x for x in q if not x["answerable"]]
    assert len(unanswerable) >= 8, len(unanswerable)
    return q


def main() -> None:
    random.seed(SEED)
    _write("docs.jsonl", _docs())
    _write("resumes.jsonl", _resumes())
    _write("jobs.jsonl", _jobs())
    _write("golden_set.jsonl", _golden())
    print(f"Wrote datasets to {OUT}")


if __name__ == "__main__":
    main()
