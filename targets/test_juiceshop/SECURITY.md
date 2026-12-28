# OWASP Juice Shop — Security Rules

## Scope
- **In scope:** `http://localhost:3000` only, including paths and APIs on that exact origin.
- **Out of scope:** All other hosts, IPs (including `127.0.0.1`), ports, schemes, redirects, external services, and other users' accounts.
- **Tool:** Burp MCP only. Confirm that its `localhost:3000` points to the operator-controlled lab before sending requests.

## Allowed
- Review existing Burp history and perform minimal, non-destructive, manually scoped HTTP checks using test-owned accounts and synthetic data.

## Prohibited
- Excessive traffic, DoS/DDoS, load/stress tests, request floods, brute force, mass scans, automated crawling, or high-volume fuzzing.
- Any test that risks service availability or stability.
- Social engineering, phishing, impersonation, or support-ticket submission.
- Notification, email, form, or other spam that could disrupt users or administrators.
- Physical security tests, third-party access, destructive changes, or bulk/sensitive-data extraction.

## Traffic limits
- Maximum **1 request in flight**, **1 request/second**, and **120 active requests/session** (including retries). No unattended replay or scanners.
- Stop immediately if errors, response delays, unintended effects, or scope uncertainty appear.

## Policy changes
- Follow the root `AGENTS.md` for high-risk written approval and suspected personal-data exposure: **stop immediately, mask evidence, and document the incident**.
- An individual test approval does not override a prohibition. Any permitted policy change must be explicitly documented by the operator and must not weaken root rules.
