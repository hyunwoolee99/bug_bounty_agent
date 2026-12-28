# OWASP Juice Shop — Target Instructions

## Context
- **Type:** Blackbox web testing of the operator-controlled local Juice Shop lab.
- **Tool:** Burp MCP only; verify its available capabilities before use.
- Follow the project-root `AGENTS.md` and this target's `SECURITY.md`. The root policy governs approvals, incident handling, evidence, and reporting; target rules may only be stricter.

## Target workflow
- Confirm Burp MCP reaches the intended lab at `http://localhost:3000`. If `localhost` resolves to a different host/container, stop.
- Prefer existing Burp history; otherwise use only small, individually selected in-scope requests. Do not launch automatic scans or crawlers.
- Document observed routes, parameters, APIs, and authentication flows in `RECON/overview.md`; log each attempt in `RECON/attempts.md`.
- Save sanitized findings in `reports/`, approvals in `docs/decisions/`, and failures/incidents in `docs/failures/` under this target.
- Use only operator-controlled test accounts and synthetic data. Apply the root approval and stop rules before every active test.
