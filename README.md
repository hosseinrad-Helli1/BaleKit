# BaleNex

An async-first Python library for the Bale Bot API.

BaleNex 0.2.0 extends the 0.1.0 foundation with additional API response handling, bot profile methods, and improvements to the async client.

The library provides generic access to Bale Bot API methods, long polling, file uploads, and Business API support.

## Requirements

- Python 3.10+
- `httpx`

## Installation

Install BaleNex from PyPI:

```bash
python -m pip install balenex
```

For local development, install the project in editable mode:

```bash
python -m pip install -e ".[dev]"
```

## Official Documentation

Bale Bot API documentation:

https://docs.bale.ai/

BaleNex's implemented features are based on the official Bale Bot API documentation. The current implementation status is listed below.

## First request

```python
import asyncio
from balenex import BaleClient


async def main():
    async with BaleClient("YOUR_BALE_TOKEN") as bot:
        me = await bot.get_me()
        print(me)

        message = await bot.send_message(
            chat_id=123456789,
            text="سلام از BaleNex",
        )
        print(message)


asyncio.run(main())
```

API method names can be called in snake_case (`get_me`) or the documented camelCase (`getMe`). The client also supports generic method access:

```python
await bot.call("methodName", {...})
```

## Polling

```python
import asyncio
from balenex import BaleClient, polling


async def main():
    async with BaleClient("YOUR_BALE_TOKEN") as bot:
        async for update in polling(bot, timeout=30):
            print(update)


asyncio.run(main())
```

The polling generator advances the offset after the consumer resumes from each yielded update. The consumer should finish processing an update before requesting the next one.

## Uploading a file

```python
from balenex import BaleClient, InputFile

# Inside an async function:
async with BaleClient("YOUR_BALE_TOKEN") as bot:
    await bot.send_document(
        chat_id=123456789,
        document=InputFile("report.pdf"),
        caption="گزارش",
    )
```

A string passed as `photo`, `document`, or another file parameter is sent as a Bale `file_id` or URL. Use `InputFile` to upload a local file.

## Business API

The official documentation describes a separate base path for Business API methods. Use the `business=True` option:

```python
await bot.call(
    "sendMessage",
    {"chat_id": 123, "text": "سلام"},
    business=True,
)
```

## Webhook

The low-level webhook API methods are available:

```python
await bot.set_webhook(url="https://example.com/bale")
await bot.get_webhook_info()
await bot.delete_webhook()
```

BaleNex does not run an HTTP server for webhook delivery yet. Your application must provide the HTTPS endpoint and pass received update JSON to its own handlers.

## Recently added Bale Bot API methods

The development branch adds response handling for these methods announced in the Bale Bot API update:

- `sendSticker` — converts a successful result to a `Message` model.
- `setMySettings`, `setMyName`, `setMyDescription`, `setMyProfilePhoto`, and `removeMyProfilePhoto` — validate boolean results.
- `getMyName` and `getMyDescription` remain available through dynamic method access; their results are currently returned as raw data.
- `User` now includes the `can_join_groups` field returned by `getMe`, when present.

These methods can be called using snake_case or camelCase names, or through `call()`. Their complete parameter schemas are not yet enforced by dedicated wrappers. The new sticker/TGS flow still needs end-to-end verification against Bale's live API before being described as fully validated.

## Current implementation status

- [x] Async HTTP client, GET/POST, JSON and multipart upload foundation
- [x] API error and network error mapping
- [x] Generic method access in snake_case and camelCase
- [x] File download foundation
- [x] Long polling primitive
- [x] Business API base path support
- [ ] Typed models for the full documented object catalog
- [ ] Handler/dispatcher and filters
- [ ] Dedicated typed wrappers and validation for every documented method
- [ ] Webhook server integration examples and integration tests against Bale
- [x] Basic response handling for the newly announced sticker and bot-profile methods
- [ ] Full typed wrappers and parameter validation for the new bot settings/profile methods
- [ ] End-to-end verification of animated TGS sticker uploads
- [ ] Typed helpers for media groups and payments

## Scope

BaleNex targets the Bale Bot HTTP API. Its current release focuses on the async client and foundational API access described in the implementation status above. Support for additional API features, including more complete typed models and helpers for stickers, media groups and payments, may be added in future releases.

The Mini App browser-side JavaScript SDK is a separate frontend SDK. BaleNex may model bot-side Mini App objects and data, but it does not reimplement the browser JavaScript runtime in Python.
