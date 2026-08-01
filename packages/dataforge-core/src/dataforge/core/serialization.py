"""Serialization utilities for DataForge domain models.

Provides JSON serialization and deserialization for all core models.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any


def _serialize_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [_serialize_value(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _serialize_value(v) for k, v in value.items()}
    if hasattr(value, "to_dict"):
        return value.to_dict()
    if hasattr(value, "__dict__"):
        return _serialize_value(vars(value))
    return str(value)


def to_json(model: Any, indent: int = 2) -> str:
    if hasattr(model, "to_dict"):
        data = model.to_dict()
    elif hasattr(model, "__dict__"):
        data = _serialize_value(vars(model))
    else:
        data = _serialize_value(model)
    return json.dumps(data, indent=indent)


def to_dict(model: Any) -> dict[str, Any]:
    if hasattr(model, "to_dict"):
        return model.to_dict()  # type: ignore[no-any-return]
    if hasattr(model, "__dict__"):
        return _serialize_value(vars(model))  # type: ignore[no-any-return]
    return _serialize_value(model)  # type: ignore[no-any-return]

