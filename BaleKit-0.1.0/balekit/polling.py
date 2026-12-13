from __future__ import annotations

import asyncio
import math
from collections.abc import AsyncIterator
from typing import Any

from .client import BaleClient
from .exceptions import BaleNetworkError, BaleResponseError
from .types.update import Update


async def get_updates(
    client: BaleClient,
    *,
    offset: int | None = None,
    limit: int = 100,
    timeout: int = 30,
) -> list[Update]:
    """Fetch updates and return them as typed Update objects."""

    if isinstance(offset, bool) or (
        offset is not None and not isinstance(offset, int)
    ):
        raise TypeError("offset must be an integer or None.")

    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer.")

    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")

    if isinstance(timeout, bool) or not isinstance(timeout, int):
        raise TypeError("timeout must be an integer.")

    if timeout < 0:
        raise ValueError("timeout cannot be negative.")

    params: dict[str, Any] = {
        "limit": limit,
        "timeout": timeout,
    }

    if offset is not None:
        params["offset"] = offset

    result = await client.call("getUpdates", params)

    if not isinstance(result, list) or any(
        not isinstance(update, Update) for update in result
    ):
        raise BaleResponseError(
            "getUpdates returned data that is not a list of Update objects."
        )

    return result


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
    ):
        raise ValueError("retry_delay must be a finite non-negative number.")

    try:
        retry_delay_is_finite = math.isfinite(retry_delay)
    except OverflowError:
        retry_delay_is_finite = False

    if not retry_delay_is_finite or retry_delay < 0:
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
