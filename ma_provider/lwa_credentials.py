"""Resolve Music Assistant form credentials without exposing secrets in errors."""
from __future__ import annotations

from typing import Any

# MA's SECURE_STRING_SUBSTITUTE, also used without MA in offline tests.
MASKED = "this_value_is_encrypted"


class CredentialError(ValueError):
    """A safe, actionable error for the setup dialog."""


async def resolve(mass: Any, instance_id: str | None, values: dict,
                  key: str, label: str) -> str:
    """Use a newly entered value, or recover an existing masked stored value.

    MA 2.9.10 passes intermediate form values through unchanged. It can also
    return encrypted or masked secure fields. Never send a mask or undecipherable
    string to Amazon, and do not silently substitute an old value after an
    explicitly cleared field or failed decryption.
    """
    value = values.get(key)
    if value is None or value == MASKED:
        if instance_id:
            try:
                stored = await mass.config.get_provider_config(instance_id)
                value = stored.get_value(key)
            except Exception:
                value = None
        else:
            value = None
    if not isinstance(value, str) or not value.strip() or value == MASKED:
        raise CredentialError(f"Re-enter {label} from your Login with Amazon Web Settings, then connect without saving first.")
    try:
        value = mass.config.decrypt_string(value).strip()
    except Exception:
        raise CredentialError(f"Could not decrypt {label}. Re-enter it from the same Login with Amazon security profile.") from None
    if not value or value == MASKED:
        raise CredentialError(f"Re-enter {label} from the same Login with Amazon security profile.")
    return value
