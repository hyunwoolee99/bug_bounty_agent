#!/usr/bin/env python3
"""Unit tests. These simulate policy decisions only; they do not contact targets."""
import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_preflight import evaluate  # noqa: E402

EXAMPLE = Path(__file__).resolve().parents[1] / "assets" / "preflight-manifest.example.json"


def valid_fixture():
    d = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    d["review"].update(root_agents_read=True, target_agents_read=True,
                        target_security_read=True, reviewed_current=True)
    d["authorization"].update(explicit_written=True, evidence_ref="signed-permission-record",
                              confirmed_current=True, allows_low_impact_baseline=True)
    d["environment"].update(tool_execution_context_verified=True, loopback_destination_verified=True)
    d["tool"].update(available=True, outbound_request_control_verified=True,
                     automatic_redirects_disabled=True, automatic_retries_disabled=True,
                     background_active_requests_disabled=True)
    d["privacy"].update(synthetic_or_public_data_only=True, redaction_and_stop_plan_verified=True)
    return d


class PreflightGateTests(unittest.TestCase):
    def assert_blocked(self, manifest, reason):
        out = evaluate(manifest)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertIn(reason, [i["code"] for i in out["issues"]])
        self.assertTrue(out["advisory_only"])

    def test_valid_offline_plan(self):
        out = evaluate(valid_fixture())
        self.assertEqual(out["status"], "READY_FOR_BASELINE")
        self.assertEqual(out["network_requests_made"], 0)

    def test_missing_incident_status(self):
        d = valid_fixture(); d["incident"].pop("unresolved")
        self.assert_blocked(d, "INCIDENT_STATUS")

    def test_ambiguous_incident_status(self):
        d = valid_fixture(); d["incident"]["unresolved"] = "false"
        self.assert_blocked(d, "INCIDENT_STATUS")

    def test_missing_target_agents_status(self):
        d = valid_fixture(); d["review"].pop("target_agents_present")
        self.assert_blocked(d, "TARGET_AGENTS_STATUS")

    def test_infinite_rate(self):
        d = valid_fixture(); d["traffic"]["approved_max_rps"] = float("inf")
        self.assert_blocked(d, "TRAFFIC_BUDGET")

    def test_missing_permission(self):
        d = valid_fixture(); d["authorization"]["explicit_written"] = False
        self.assert_blocked(d, "AUTHORIZATION")

    def test_missing_security_review(self):
        d = valid_fixture(); d["review"]["target_security_read"] = False
        self.assert_blocked(d, "POLICY_REVIEW")

    def test_open_incident(self):
        d = valid_fixture(); d["incident"]["unresolved"] = True
        self.assertEqual(evaluate(d)["status"], "STOPPED")

    def test_loopback_container_unverified(self):
        d = valid_fixture(); d["environment"]["loopback_destination_verified"] = False
        self.assert_blocked(d, "LOOPBACK_CONTEXT")

    def test_offscope_redirect_as_new_request(self):
        d = valid_fixture(); d["baseline_requests"][0]["url"] = "https://example.org/"
        self.assert_blocked(d, "REQUEST_ORIGIN")

    def test_automatic_redirects(self):
        d = valid_fixture(); d["tool"]["automatic_redirects_disabled"] = False
        self.assert_blocked(d, "TOOL_CONTROLS")

    def test_budget_exceeded(self):
        d = valid_fixture(); d["traffic"]["approved_max_requests"] = 0
        self.assert_blocked(d, "TRAFFIC_BUDGET")

    def test_state_changing_method(self):
        d = valid_fixture(); d["baseline_requests"][0]["method"] = "POST"
        self.assert_blocked(d, "REQUEST_METHOD")

    def test_path_prefix_boundary(self):
        d = valid_fixture(); d["scope"]["allowed_path_prefixes"] = ["/app"]
        d["baseline_requests"][0]["url"] = "http://localhost:3000/application"
        self.assert_blocked(d, "REQUEST_PATH")

    def test_excluded_path(self):
        d = valid_fixture(); d["scope"]["excluded_path_prefixes"] = ["/admin"]
        d["baseline_requests"][0]["url"] = "http://localhost:3000/admin/"
        self.assert_blocked(d, "REQUEST_EXCLUDED")

    def test_url_userinfo(self):
        d = valid_fixture(); d["baseline_requests"][0]["url"] = "http://admin:secret@localhost:3000/"
        self.assert_blocked(d, "REQUEST_URL")

    def test_dot_segment(self):
        d = valid_fixture(); d["baseline_requests"][0]["url"] = "http://localhost:3000/../../admin"
        self.assert_blocked(d, "REQUEST_URL")

    def test_anonymous_does_not_require_account(self):
        d = valid_fixture(); d["authentication"].update(test_account_owned=False)
        self.assertEqual(evaluate(d)["status"], "READY_FOR_BASELINE")

    def test_auth_requires_approved_account(self):
        d = valid_fixture(); d["baseline_requests"][0]["auth_state"] = "authenticated"
        self.assert_blocked(d, "AUTH_ACCOUNT")

    def test_unverified_privacy_handling(self):
        d = valid_fixture(); d["privacy"]["redaction_and_stop_plan_verified"] = False
        self.assert_blocked(d, "PRIVACY_GUARD")

    def test_expired_authorization(self):
        d = valid_fixture(); d["authorization"]["valid_until_utc"] = "2020-01-01T00:00:00Z"
        self.assert_blocked(d, "AUTHORIZATION_EXPIRED")

    def test_scheme_mismatch(self):
        d = valid_fixture(); d["baseline_requests"][0]["url"] = "https://localhost:3000/"
        self.assert_blocked(d, "REQUEST_ORIGIN")

    def test_invalid_method_type(self):
        d = valid_fixture(); d["baseline_requests"][0]["method"] = ["GET"]
        self.assert_blocked(d, "REQUEST_METHOD")

    def test_explicit_zero_port(self):
        d = valid_fixture(); d["baseline_requests"][0]["url"] = "http://localhost:0/"
        self.assert_blocked(d, "REQUEST_URL")

    def test_query_string_in_baseline(self):
        d = valid_fixture(); d["baseline_requests"][0]["url"] = "http://localhost:3000/?token=secret"
        self.assert_blocked(d, "REQUEST_URL")

    def test_unplanned_second_request(self):
        d = valid_fixture(); d["baseline_requests"].append(copy.deepcopy(d["baseline_requests"][0]))
        self.assert_blocked(d, "PLAN_COUNT")


if __name__ == "__main__":
    unittest.main(verbosity=2)
