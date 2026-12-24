"""Shared API/CLI adaptation proposal contract requiring re-approval on change (TA-01)."""

from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping

PROPOSAL_SCHEMA = "digitaltwin.twinapi.adaptation-proposal/v1"


def _digest(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def build_adaptation_proposal(
    *,
    surface: str,
    source: str,
    revision: str,
    input_payload: Mapping[str, Any],
) -> dict[str, Any]:
    """Create a canonical proposal shared by REST/API and CLI surfaces."""
    if surface not in {"api", "cli"}:
        raise ValueError("surface must be 'api' or 'cli'")
    if not source.strip() or not revision.strip():
        raise ValueError("source and revision must be non-empty")

    binding = {"source": source.strip(), "revision": revision.strip(), "input": dict(input_payload)}
    return {
        "schema": PROPOSAL_SCHEMA,
        "surface": surface,
        "source": binding["source"],
        "revision": binding["revision"],
        "input_binding_sha256": _digest(binding),
        "status": "PROPOSED_PENDING_APPROVAL",
        "deployment_verified": False,
    }


def verify_proposal_acceptance(
    proposal: Mapping[str, Any],
    *,
    approved_binding_sha256: str | None,
) -> dict[str, Any]:
    """Verify prior acceptance still matches exact input and revision binding."""
    current = proposal.get("input_binding_sha256")
    valid = isinstance(approved_binding_sha256, str) and approved_binding_sha256 == current
    return {
        "schema": PROPOSAL_SCHEMA,
        "accepted": valid,
        "status": "APPROVED" if valid else "REAPPROVAL_REQUIRED",
        "input_binding_sha256": current,
    }
