---
name: blackbox-preflight-baseline
description: Verify readiness for an authorized blackbox web assessment and capture a minimal, sanitized HTTP behavior baseline. Use before active web reconnaissance or when authorization, scope, execution context, or tools change.
---

# Blackbox Web Preflight & Baseline

Follow the root `AGENTS.md` and target `SECURITY.md`/`AGENTS.md`. This skill defines the **procedure**, not new testing permissions. Do not modify policy files.

## Inputs

- Target directory and current authorization/scope references (allowed origins, paths, methods, exclusions).
- Tool and execution context, including where `localhost` resolves.
- Approved traffic budget and a finite list of known-safe baseline requests.
- Test-owned credentials only if an authenticated baseline is authorized; otherwise mark it `NOT_TESTED`.
- Incident status and applicable data-handling constraints.

If essential evidence is missing or inconsistent, mark active testing `BLOCKED`. Use [preflight gates](references/requirements.md) for detailed checks. The optional `python3 scripts/check_preflight.py <manifest.json>` validates structured inputs **offline**; it does not verify authorization or enforce tool calls.

## Procedure

### Preflight

1. Verify current authorization and exact scope from policy evidence. Validate each planned URL, method, redirect destination, and relevant time restriction; do not assume a tool's `localhost` is the target host.
2. Check observed tool capabilities and settings. Disable or rule out automatic redirect following, retries, scanning, and background traffic. Confirm that the runtime can enforce the approved request budget (total count, rate, concurrency).
3. For each baseline request, record URL, method, authentication state, purpose, expected side effects, and budget cost. Use only known-safe, authorized requests; do not guess endpoints or create accounts.
4. Check for unresolved incidents and the ability to stop and sanitize output. If any preflight gate fails, do not send requests.

### Baseline

5. Execute only the approved minimal plan after all gates pass. Prefer safe `GET`/`HEAD` requests, but do not assume their methods guarantee no side effects. Do not follow redirects automatically; reassess each destination before any subsequent request.
6. Record UTC timestamp, request ID, sanitized URL, method, authentication state, status, response media type, redirect destination, safe header metadata, and coarse response shape. Never store secrets or private response bodies. Attribute observed versions only to evidenced components.
7. Compare observations with expected behavior. Record every attempt and its outcome in `RECON/attempts.md`; summarize in `RECON/preflight.md` and `RECON/baseline.md`, with a short link from `RECON/overview.md`.

### Handoff

8. Report one outcome:
   - `READY_FOR_RECON`: minimum authorized baseline observed; no safety blocker.
   - `PARTIAL`: at least one valid observation; planned coverage remains incomplete.
   - `BLOCKED`: required preflight evidence or controls are missing or conflicting.
   - `STOPPED`: incident or unexpected unsafe behavior; follow the root incident procedure.
9. State untested areas, remaining budget, evidence references, and permitted next steps. A baseline does not authorize further tests or establish that the target is secure.

Use the [baseline template](assets/baseline-template.md) for output fields. Detailed gate and completion criteria remain in [requirements](references/requirements.md).
