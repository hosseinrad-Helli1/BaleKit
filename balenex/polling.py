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
    if not isinstance(client, BaleClient):
        raise TypeError("client must be a BaleClient.")

    if offset is not None and (
        not isinstance(offset, int) or isinstance(offset, bool)
    ):
        raise TypeError("offset must be an integer or None.")

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise TypeError("limit must be an integer.")

    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")

    if not isinstance(timeout, int) or isinstance(timeout, bool):
        raise TypeError("timeout must be an integer.")

    if timeout < 0:
        raise ValueError("timeout cannot be negative.")

    params: dict[str, Any] = {"limit": limit, "timeout": timeout}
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
    """Yield updates one by one; the next offset is advanced after consumer resumes."""
    if (
        not isinstance(retry_delay, (int, float))
        or isinstance(retry_delay, bool)
    ):
        raise TypeError("retry_delay must be a number.")

    if not math.isfinite(retry_delay) or retry_delay < 0:
        raise ValueError("retry_delay must be a finite non-negative number.")
    while True:
        try:
            updates = await get_updates(
                client, offset=offset, limit=limit, timeout=timeout
            )
            if not updates:
                await asyncio.sleep(retry_delay)
                continue
            for update in updates:
                yield update
                update_id = update.update_id

                if isinstance(update_id, int):
                    offset = max(offset or 0, update_id + 1)
        except asyncio.CancelledError:
            raise
        except BaleNetworkError:
            await asyncio.sleep(retry_delay)
