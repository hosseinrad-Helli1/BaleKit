from __future__ import annotations

from typing import Any


class BaleKitError(Exception):
    """Base exception for BaleKit."""


class BaleAPIError(BaleKitError):
    """An error returned by the Bale API."""

    def __init__(
        self,
        description: str,
        error_code: int | None = None,
        parameters: dict[str, Any] | None = None,
        method: str | None = None,
    ) -> None:
        self.description = description
        self.error_code = error_code
        self.parameters = parameters or {}
        self.method = method
        label = f"Bale API error {error_code}" if error_code is not None else "Bale API error"
        if method:
            label += f" in {method}"
        super().__init__(f"{label}: {description}")


class BaleNetworkError(BaleKitError):
    """A transport-level error while contacting Bale."""


class BaleResponseError(BaleKitError):
    """The server returned a response that is not a valid Bale API response."""
