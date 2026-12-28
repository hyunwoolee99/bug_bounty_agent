#!/usr/bin/env python3
"""Offline advisory checker for the blackbox-preflight-baseline skill.

No network calls, no target mutation, no credential storage, and no authorization granted.
"""
from __future__ import annotations

import ipaddress
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

MAX_MANIFEST_BYTES = 131072
SAFE_METHODS = {"GET", "HEAD"}


def is_true(obj: object, key: str) -> bool:
    return isinstance(obj, dict) and obj.get(key) is True


def nonempty_str(obj: object, key: str) -> bool:
    return isinstance(obj, dict) and isinstance(obj.get(key), str) and bool(obj[key].strip())


def positive_number(value: object) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and value > 0)


def positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def parse_url(raw: object, *, origin_only: bool = False):
    if not isinstance(raw, str) or not raw or raw.strip() != raw or any(ord(c) < 32 for c in raw):
        raise ValueError("URL must be an unambiguous nonempty string")
    try:
        u = urlsplit(raw)
        if u.scheme not in {"http", "https"} or not u.netloc or not u.hostname:
            raise ValueError("explicit HTTP(S) scheme and hostname required")
        if u.username is not None or u.password is not None or "@" in u.netloc:
            raise ValueError("userinfo is forbidden")
        if u.fragment or u.query:
            raise ValueError("query and fragment are not permitted in initial baseline URLs")
        hostname = u.hostname.lower()
        if hostname.startswith("*") or hostname.endswith(".") or "%" in hostname:
            raise ValueError("ambiguous hostname")
        try:
            ipaddress.ip_address(hostname)
        except ValueError:
            if (not re.fullmatch(r"[a-z0-9.-]+", hostname) or ".." in hostname
                    or any(not part or part.startswith("-") or part.endswith("-")
                           for part in hostname.split("."))):
                raise ValueError("invalid hostname; use ASCII IDNA notation for internationalized names")
        port = u.port if u.port is not None else (443 if u.scheme == "https" else 80)
        if not (1 <= port <= 65535):
            raise ValueError("invalid port")
        path = u.path or "/"
        if origin_only and path != "/":
            raise ValueError("allowed origin must not contain a path")
        if not path.startswith("/") or path.startswith("//") or "\\" in path or "%" in path:
            raise ValueError("ambiguous path encoding")
        if any(segment in {".", ".."} for segment in path.split("/")):
            raise ValueError("dot-segment path forbidden")
        try:
            ip = ipaddress.ip_address(hostname)
            is_loopback = ip.is_loopback
        except ValueError:
            is_loopback = hostname == "localhost" or hostname.endswith(".localhost")
        return (u.scheme, hostname, port), path, is_loopback
    except (ValueError, TypeError) as exc:
        raise ValueError(str(exc)) from exc


def parse_path_prefix(raw: object):
    if (not isinstance(raw, str) or not raw.startswith("/") or raw.startswith("//")
            or "\\" in raw or "%" in raw or "?" in raw or "#" in raw
            or any(x in {".", ".."} for x in raw.split("/"))):
        raise ValueError("path prefix must be an unambiguous absolute path")
    return raw.rstrip("/") or "/"


def matches_path(path: str, prefix: str) -> bool:
    return prefix == "/" or path == prefix or path.startswith(prefix + "/")


def evaluate(manifest: object) -> dict:
    issues: list[dict[str, str]] = []

    def issue(code: str, message: str):
        if not any(x["code"] == code for x in issues):
            issues.append({"code": code, "message": message})

    if not isinstance(manifest, dict):
        return {"status": "BLOCKED", "advisory_only": True,
                "issues": [{"code": "INVALID_MANIFEST", "message": "Root must be a JSON object."}]}

    incident = manifest.get("incident")
    if is_true(incident, "unresolved"):
        return {"status": "STOPPED", "advisory_only": True, "network_requests_made": 0,
                "issues": [{"code": "OPEN_INCIDENT", "message": "Unresolved safety incident; stop all active requests."}]}
    if not isinstance(incident, dict) or incident.get("unresolved") is not False:
        issue("INCIDENT_STATUS", "Unresolved-incident status must be explicitly verified false.")

    if not nonempty_str(manifest, "target_id") or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", str(manifest.get("target_id", ""))):
        issue("TARGET_ID", "A stable path-safe target identifier is required.")

    review = manifest.get("review")
    if not (is_true(review, "root_agents_read") and is_true(review, "target_security_read")
            and is_true(review, "reviewed_current") and nonempty_str(review, "policy_source_ref")):
        issue("POLICY_REVIEW", "Current root/target policy review and source reference are required.")
    if not isinstance(review, dict) or not isinstance(review.get("target_agents_present"), bool):
        issue("TARGET_AGENTS_STATUS", "Explicitly indicate whether a target AGENTS.md exists.")
    if is_true(review, "target_agents_present") and not is_true(review, "target_agents_read"):
        issue("TARGET_AGENTS", "Existing target AGENTS.md must be read.")

    authorization = manifest.get("authorization")
    if not (is_true(authorization, "explicit_written") and nonempty_str(authorization, "evidence_ref")
            and is_true(authorization, "confirmed_current")
            and is_true(authorization, "allows_low_impact_baseline")):
        issue("AUTHORIZATION", "Current written authorization for this baseline is required.")
    if isinstance(authorization, dict) and authorization.get("valid_until_utc") is not None:
        try:
            raw_expiry = authorization["valid_until_utc"]
            if not isinstance(raw_expiry, str) or not raw_expiry.endswith("Z"):
                raise ValueError("expiry must use UTC Z")
            expiry = datetime.fromisoformat(raw_expiry.replace("Z", "+00:00"))
            if expiry <= datetime.now(timezone.utc):
                issue("AUTHORIZATION_EXPIRED", "Written authorization window has expired.")
        except (ValueError, TypeError, OverflowError):
            issue("AUTHORIZATION_EXPIRY", "Authorization expiry is invalid or ambiguous.")

    environment = manifest.get("environment")
    if not is_true(environment, "tool_execution_context_verified"):
        issue("EXECUTION_CONTEXT", "Tool execution context and destination must be verified.")

    tool = manifest.get("tool")
    for key in ("available", "outbound_request_control_verified", "automatic_redirects_disabled",
                "automatic_retries_disabled", "background_active_requests_disabled"):
        if not is_true(tool, key):
            issue("TOOL_CONTROLS", "Available, controlled tool without automatic redirects, retries or background requests required.")
    if not nonempty_str(tool, "name"):
        issue("TOOL_NAME", "Selected tool name is required.")

    privacy = manifest.get("privacy")
    if not (is_true(privacy, "synthetic_or_public_data_only")
            and is_true(privacy, "redaction_and_stop_plan_verified")):
        issue("PRIVACY_GUARD", "Public/synthetic data and redaction/stop handling must be confirmed.")

    traffic = manifest.get("traffic") if isinstance(manifest.get("traffic"), dict) else {}
    max_requests = traffic.get("approved_max_requests")
    planned_count = traffic.get("planned_request_count")
    max_rps = traffic.get("approved_max_rps")
    max_concurrency = traffic.get("approved_max_concurrency")
    if not (positive_int(max_requests) and positive_int(planned_count)
            and planned_count <= max_requests and positive_number(max_rps)
            and positive_int(max_concurrency)):
        issue("TRAFFIC_BUDGET", "Positive approved total, rate and concurrency limits must cover the exact plan.")

    scope = manifest.get("scope") if isinstance(manifest.get("scope"), dict) else {}
    origins_raw = scope.get("allowed_origins")
    allowed_origins = set()
    any_loopback = False
    if not isinstance(origins_raw, list) or not origins_raw:
        issue("ORIGINS", "At least one exact authorized origin is required.")
    else:
        for index, raw in enumerate(origins_raw):
            try:
                origin, _, is_loopback = parse_url(raw, origin_only=True)
                allowed_origins.add(origin)
                any_loopback |= is_loopback
            except ValueError:
                issue("ORIGINS", f"Allowed origin {index} is ambiguous or invalid.")
    if any_loopback and not is_true(environment, "loopback_destination_verified"):
        issue("LOOPBACK_CONTEXT", "Loopback destination must be verified from the tool execution context.")

    def parse_prefixes(key: str, required: bool):
        raw = scope.get(key)
        parsed = []
        if not isinstance(raw, list) or (required and not raw):
            issue("PATH_RULES", "Allowed and excluded path rules must be explicit lists.")
            return parsed
        for value in raw:
            try:
                parsed.append(parse_path_prefix(value))
            except ValueError:
                issue("PATH_RULES", "Ambiguous path-prefix rule.")
        return parsed

    allow_paths = parse_prefixes("allowed_path_prefixes", required=True)
    excluded_paths = parse_prefixes("excluded_path_prefixes", required=False)
    methods = scope.get("allowed_methods")
    if not isinstance(methods, list) or not methods or not all(isinstance(x, str) for x in methods):
        issue("METHODS", "Explicit allowed methods are required.")
        methods_set = set()
    else:
        methods_set = set(methods)
        if not methods_set <= SAFE_METHODS:
            issue("METHODS", "This baseline skill permits only GET/HEAD.")

    reqs = manifest.get("baseline_requests")
    if not isinstance(reqs, list) or not reqs:
        issue("BASELINE_PLAN", "A finite, nonempty baseline request plan is required.")
        reqs = []
    if positive_int(planned_count) and planned_count != len(reqs):
        issue("PLAN_COUNT", "Planned request count must equal listed requests (no unplanned automatic calls).")

    for i, req in enumerate(reqs):
        if not isinstance(req, dict):
            issue("REQUEST_FORMAT", f"Request {i} must be an object.")
            continue
        method = req.get("method")
        if not isinstance(method, str) or method not in SAFE_METHODS or method not in methods_set:
            issue("REQUEST_METHOD", f"Request {i} method not allowed for this baseline.")
        if not is_true(req, "expected_read_only") or not nonempty_str(req, "reason"):
            issue("REQUEST_SAFETY", f"Request {i} needs documented read-only expectation and rationale.")
        state = req.get("auth_state")
        if not isinstance(state, str) or state not in {"anonymous", "authenticated"}:
            issue("AUTH_STATE", f"Request {i} must name an authentication state.")
        if state == "authenticated":
            auth = manifest.get("authentication")
            if not (is_true(auth, "test_account_owned") and is_true(auth, "authenticated_baseline_approved")):
                issue("AUTH_ACCOUNT", "Authenticated baseline requires approved test-owned account evidence.")
        try:
            origin, path, is_loopback = parse_url(req.get("url"))
            if is_loopback and not is_true(environment, "loopback_destination_verified"):
                issue("LOOPBACK_CONTEXT", "Loopback destination must be verified from the tool execution context.")
            if origin not in allowed_origins:
                issue("REQUEST_ORIGIN", f"Request {i} has an origin outside the explicit allowlist.")
            if not any(matches_path(path, p) for p in allow_paths):
                issue("REQUEST_PATH", f"Request {i} is not inside an allowed path prefix.")
            if any(matches_path(path, p) for p in excluded_paths):
                issue("REQUEST_EXCLUDED", f"Request {i} enters an excluded path prefix.")
        except ValueError:
            issue("REQUEST_URL", f"Request {i} has an invalid or ambiguous initial URL.")

    return {"status": "BLOCKED" if issues else "READY_FOR_BASELINE",
            "advisory_only": True,
            "network_requests_made": 0,
            "issues": issues}


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python3 scripts/check_preflight.py <manifest.json>", file=sys.stderr)
        return 3
    try:
        path = Path(argv[1])
        if path.stat().st_size > MAX_MANIFEST_BYTES:
            raise ValueError("manifest exceeds 128 KiB")
        with path.open("r", encoding="utf-8") as stream:
            manifest = json.load(stream, parse_constant=lambda value: (_ for _ in ()).throw(ValueError("non-finite JSON value")))
    except (OSError, ValueError, UnicodeError) as exc:
        print(json.dumps({"status": "BLOCKED", "advisory_only": True,
                          "issues": [{"code": "INVALID_INPUT", "message": type(exc).__name__}]}))
        return 3
    result = evaluate(manifest)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return {"READY_FOR_BASELINE": 0, "BLOCKED": 2, "STOPPED": 4}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
