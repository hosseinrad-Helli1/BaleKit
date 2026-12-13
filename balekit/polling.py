from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

from .client import BaleClient


async def get_updates(
    client: BaleClient,
    *,
    offset: int | None = None,
    limit: int = 100,
    timeout: int = 30,
) -> list[dict[str, Any]]:
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100.")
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
) -> AsyncIterator[dict[str, Any]]:
    """Yield updates one by one; the next offset is advanced after consumer resumes."""
    while True:
        try:
            updates = await get_updates(
                client, offset=offset, limit=limit, timeout=timeout
            )
            for update in updates:
                yield update
                update_id = update.get("update_id")
                if isinstance(update_id, int):
                    offset = max(offset or 0, update_id + 1)
        except asyncio.CancelledError:
            raise
        except Exception:
            await asyncio.sleep(retry_delay)
