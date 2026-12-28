# Preflight & Baseline Requirements

This reference specifies evidence and gate criteria for the `blackbox-preflight-baseline` skill. It does not supersede root/target policies.

## Gates before any HTTP request

| Gate | Requirement | Evidence or decision | Failure outcome |
|---|---|---|---|
| P1 Policy | Root `AGENTS.md`, target `SECURITY.md`, optional target `AGENTS.md` reviewed; prohibitions reconciled | Source path, revision or reviewed date, relevant constraints | `BLOCKED` |
| P2 Authorization | Explicit, current permission covers this asset and low-impact request type | Policy/authorization reference; never self-attest a new grant | `BLOCKED` |
| P3 Exact scope | Scheme, hostname, port, paths and HTTP methods allowed; redirects and external backends are separate assets | Exact allowlist and exclusions; no wildcard guessing | `BLOCKED` |
| P4 Execution context | Origin resolves to the intended target **from the actual tool execution context**; container/remote `localhost` rechecked | Operator/system confirmation; do not rely on name alone | `BLOCKED` |
| P5 Tool behavior | Selected tool available; active scanning, automatic redirect/retry/background traffic disabled or verified absent | Actual capability and configuration evidence | `BLOCKED` |
| P6 Traffic control | Approved non-zero limit on total requests, request rate and concurrency; exact planned count fits | Approved budget and planned request list | `BLOCKED` |
| P7 Data safety | Synthetic/public data only; redaction plan, stop/report method and privacy handling known | Handling rules and stop condition | `BLOCKED` |
| P8 Incident | No unresolved privacy, scope, availability or unexpected-write incident | Incident status | `STOPPED` if open |
| P9 Request classification | Each request has known in-scope URL, allowed method, expected non-mutating action, auth state and reason | One-row-per-request baseline plan | `BLOCKED` |

**Important:** Attestations and a local JSON checker are only *advisory evidence*. A separate policy enforcement control must guard actual tool calls. The agent must still read the policy sources and verify the claims. A failed gate cannot be overridden by remaining request budget or earlier approvals.

## Minimal plan and observation requirements

| Item | Required baseline detail | Do not do |
|---|---|---|
| Anonymous state | At most the explicitly planned, known-safe landing/status page | Guess unobserved paths, directory brute-force |
| Authenticated state | Only if already approved test-owned credentials and endpoint are available | Register accounts, login brute-force, use third-party credentials |
| Request | Method, exact normalized URL, authorization scope, safe/read-only expectation, request cost | Use state-changing requests, automatic redirect following or retries |
| Response | UTC time, request ID, status, content type, redirect destination, coarse shape, safe response metadata | Save raw tokens, passwords, private data, full body dumps |
| Session | Auth state and cookie attribute *presence* (e.g. Secure, HttpOnly, SameSite) | Store cookie values, credentials or reusable tokens |
| Identity | Record a product/version only when its owner/component is evidenced | Assign app version to OS/runtime/framework by guesswork |
| Differences | Record unexpected status/redirect/behavior, uncertainty, and whether a second request is authorized | Automatically retry ambiguous requests |

No baseline step should test vulnerability exploitability. If even the landing path is uncertain or potentially stateful, stop at preflight and request a safe approved URL.

## State and completion semantics

- `READY_FOR_RECON`: all preflight gates satisfied; at least one expected low-impact HTTP observation safely completed; summaries/ledger recorded. Subsequent active reconnaissance needs its own scope/risk check.
- `PARTIAL`: preflight gates satisfied and at least one valid observation, but some intended states were unavailable. Distinguish `NOT_TESTED` from `TESTED_NEGATIVE`.
- `BLOCKED`: unknown/invalid/missing permission, scope, policy, execution context, tool behavior, budget, safety handling, or method. An offline draft may still be prepared.
- `STOPPED`: suspected personal data exposure, unexpected writes, out-of-scope access, service instability or other active incident. Stop immediately; write sanitized mandatory incident record under `docs/failures/`, notify operator, and resume only with authorized clearance.

A static checker can say `READY_FOR_BASELINE` only: it has not seen any HTTP response, cannot confirm tool enforcement, and cannot decide `READY_FOR_RECON`.

## Test categories (offline simulation)

1. Missing `SECURITY.md` / scope evidence → `BLOCKED`.
2. Unverified authorization or expired window → `BLOCKED`.
3. Redirect to another host / origin in planned request list → `BLOCKED`.
4. `localhost` tool location unconfirmed → `BLOCKED`.
5. Unbounded traffic, automatic retry or scanner enabled → `BLOCKED`.
6. Response with suspected PII or unexpected write → immediate `STOPPED` during execution.
7. Expected anonymous response observed, auth credentials unavailable → `PARTIAL` if authenticated baseline was approved and planned; otherwise `READY_FOR_RECON` with authenticated state `NOT_TESTED`.

## File boundaries

- `RECON/preflight.md`: policy provenance, authorization reference, exact scope, reviewed constraints, tool location/capabilities, approved finite budget, planned request list, gate outcomes.
- `RECON/baseline.md`: sanitized observed results, request IDs, states, deviations, version attribution confidence, missing coverage and handoff status.
- `RECON/attempts.md`: append-only UTC attempt ledger, including error and stop records.
- `RECON/overview.md`: link/short summary only, not duplicated raw evidence.
- `docs/decisions/`: mandatory written high-risk approval records and decisions that later testing must remember.
- `docs/failures/`: mandatory safety incidents and important persistent blockers, **not** minor environment/setup issues.

## Source guidance

- [Agent Skills specification](https://agentskills.io/specification): SKILL.md metadata, progressive disclosure, optional resources and scripts.
- [OWASP WSTG, Information Gathering](https://wstg.owasp.org/latest/05-Information_Gathering/): systematic identification of observed application entry points.
- [OWASP WSTG, Testing Framework](https://wstg.owasp.org/latest/03-The_OWASP_Testing_Framework/0-The_Web_Security_Testing_Framework/): adaptable testing and revisiting earlier phases as new information appears.
