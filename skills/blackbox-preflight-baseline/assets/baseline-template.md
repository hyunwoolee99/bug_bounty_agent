# Preflight & Baseline Record — <target-id>

## Preflight
- **Review time (UTC):** UNKNOWN
- **Project/target rule references:** UNKNOWN
- **Written authorization evidence and validity:** UNKNOWN
- **Tool execution context / intended destination:** UNKNOWN
- **Exact allowed origins, paths and methods:** UNKNOWN
- **Exclusions / redirect handling:** UNKNOWN
- **Tools and observed safe-request controls:** UNKNOWN
- **Approved total / rate / concurrency / planned:** UNKNOWN
- **Data handling and incident status:** UNKNOWN
- **Gate result:** BLOCKED | READY_FOR_BASELINE | STOPPED
- **Why blocked / missing facts:** UNKNOWN

## Exact baseline plan

| ID | Method | URL (no secrets) | Auth state | Why safe/needed | Cost | Status |
|---|---|---|---|---|---:|---|
| B-01 | GET | UNKNOWN | anonymous | UNKNOWN | 1 | NOT_TESTED |

## Observed baseline

| ID | UTC | Request/evidence ID | Status | Content type | Redirect (sanitized) | Body shape / size class | Observed/inferred |
|---|---|---|---|---|---|---|---|
| B-01 | NOT_TESTED | NONE | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |

- **Cookie attributes (names/values excluded):** UNKNOWN
- **Expected vs actual / uncertainty:** UNKNOWN
- **Product and version attribution, with evidence:** UNKNOWN
- **Sensitive data retained:** NONE (do not copy PII/secrets)
- **Budget consumed / remaining:** 0 / UNKNOWN
- **Stopped on incident?** NO / YES (sanitized incident reference)

## Handoff
- **Outcome:** BLOCKED | STOPPED | PARTIAL | READY_FOR_RECON
- **Uncovered auth states / endpoints:** NOT_TESTED
- **Next safe reconnaissance candidates:** NONE until permitted
- **Open safety restrictions:** UNKNOWN
- **Ledger link:** `RECON/attempts.md`

Do not create `/docs` entries for routine environment fixes; use `/docs` only for mandatory approvals, material decisions and consequential failures/incidents.
