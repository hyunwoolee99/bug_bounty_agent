# Blackbox Preflight & Baseline Skill

This is an **independent Agent Skill**. It does not modify or replace the project root `AGENTS.md` and it does not install itself into an agent runtime.

## Install

Copy the whole `blackbox-preflight-baseline/` directory into a skill directory supported by your agent runtime. The supported discovery path depends on that runtime. Example project organization:

```text
proj/
  AGENTS.md                         # existing; leave unchanged
  skills/
    blackbox-preflight-baseline/
      SKILL.md
      references/requirements.md
      assets/preflight-manifest.example.json
      assets/baseline-template.md
      scripts/check_preflight.py
      scripts/test_preflight.py
  targets/<target-id>/
    SECURITY.md
    AGENTS.md                       # optional target-specific instructions
    RECON/
```

A folder under `proj/skills/` is only an organizational example; configure the runtime's skill discovery location as required. Do not add this skill to `AGENTS.md` until the operator explicitly requests it.

## Use

1. Ask the agent to run the `blackbox-preflight-baseline` skill before any active blackbox web testing.
2. Read the applicable policy documents and confirm permission independently. A JSON manifest never grants authorization.
3. Copy `assets/preflight-manifest.example.json` to a **target-local** working file. Fill every requirement from verified evidence, not assumptions.
4. Run the offline advisory checker from the skill directory:

   ```bash
   python3 scripts/check_preflight.py /path/to/target-local-preflight.json
   ```

   Exit `0`: `READY_FOR_BASELINE` (no HTTP request has been made); `2`: `BLOCKED`; `3`: invalid input; `4`: `STOPPED`.
5. Only after the human/agent checks and actual tool policy enforcement are in place, capture the authorized minimum baseline. Use `assets/baseline-template.md` to create target-local `RECON/preflight.md` and `RECON/baseline.md`; maintain the append-only attempt ledger.

## Verify the skill

```bash
python3 scripts/test_preflight.py
```

The tests only simulate policy decisions. They do not access the web, exercise Burp MCP, establish authorization or demonstrate live enforcement.
