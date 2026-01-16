from __future__ import annotations

from typing import Any, Dict


def validate_request(payload: Dict[str, Any]) -> None:
    if not isinstance(payload, dict):
        raise ValueError("Request payload must be a JSON object")
    if "sequence" not in payload:
        raise ValueError("Missing required field: sequence")
