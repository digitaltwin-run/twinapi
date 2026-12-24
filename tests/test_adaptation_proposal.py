"""Tests for TA-01 shared API/CLI adaptation proposal contract."""

from twinapi.adaptation_proposal import build_adaptation_proposal, verify_proposal_acceptance


def test_api_and_cli_share_binding_and_revision_change_requires_reapproval():
    api_p = build_adaptation_proposal(surface="api", source="twin:a", revision="r1", input_payload={"x": 1})
    cli_p = build_adaptation_proposal(surface="cli", source="twin:a", revision="r1", input_payload={"x": 1})
    assert api_p["input_binding_sha256"] == cli_p["input_binding_sha256"]
    assert verify_proposal_acceptance(api_p, approved_binding_sha256=api_p["input_binding_sha256"])["accepted"] is True

    changed_rev = build_adaptation_proposal(surface="api", source="twin:a", revision="r2", input_payload={"x": 1})
    check = verify_proposal_acceptance(changed_rev, approved_binding_sha256=api_p["input_binding_sha256"])
    assert check["accepted"] is False
    assert check["status"] == "REAPPROVAL_REQUIRED"
