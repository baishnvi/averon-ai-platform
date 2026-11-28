# ADR 0001: One platform, two product modules

Status: Accepted

Context: single GPU, shared retrieval/guard/eval; two products (Counsellor Assist, Hirrx Match).

Decision: one repository with shared core and two product modules.

Consequences: shared infra cost; data isolation via separate indexes/access control.