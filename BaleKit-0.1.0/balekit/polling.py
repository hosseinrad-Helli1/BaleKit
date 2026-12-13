from __future__ import annotations

import asyncio
import math
from collections.abc import AsyncIterator
from typing import Any

from .client import BaleClient
from .exceptions import BaleNetworkError
from .types.update import Update


async def get_updates(
    client: BaleClient,
    *,
    offset: int | None = None,
    limit: int = 100,
    timeout: int = 30,
) -> list[Update]:
    """Fetch updates and return them as typed Update objects."""

    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")

    if timeout < 0:
        raise ValueError("timeout cannot be negative.")

    params: dict[str, Any] = {
        "limit": limit,
        "timeout": timeout,
    }

    if offset is not None:
        params["offset"] = offset

    result = await client.call("getUpdates", params)
    return result or []


async def polling(
    client: BaleClient,
    *,
    offset: int | None = None,
    limit: int = 100,
    timeout: int = 30,
    retry_delay: float = 1.0,
) -> AsyncIterator[Update]:
    """Yield typed updates and advance the offset after each yielded update.

    Only network errors are retried. API and response errors are propagated
    so callers can handle configuration and programming problems.
    """

    if (
        isinstance(retry_delay, bool)
        or not isinstance(retry_delay, (int, float))
        or not math.isfinite(retry_delay)
        or retry_delay < 0
    ):
        raise ValueError("retry_delay must be a finite non-negative number.")

    while True:
        try:
            updates = await get_updates(
                client,
                offset=offset,
                limit=limit,
                timeout=timeout,
            )
        except BaleNetworkError:
            await asyncio.sleep(retry_delay)
            continue

        for update in updates:
            yield update

            next_offset = update.update_id + 1
            if offset is None or next_offset > offset:
                offset = next_offset
