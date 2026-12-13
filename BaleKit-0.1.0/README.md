# BaleKit

An async-first Python library for the Bale Bot API. This is the first foundation release (`0.1.0`), not yet a claim that every documented method has a dedicated typed wrapper.

## Requirements

- Python 3.10+
- `httpx`

Install in editable mode:

```bash
python -m pip install -e .
```

## Official Documentation

Bale Bot API:
https://docs.bale.ai/

All API methods, data models, and behaviors in BaleKit
are implemented based on the official Bale documentation.

## First request

```python
import asyncio
from balekit import BaleClient

async def main():
    async with BaleClient("YOUR_BALE_TOKEN") as bot:
        me = await bot.get_me()
        print(me)
        message = await bot.send_message(chat_id=123456789, text="سلام از BaleKit")
        print(message)

asyncio.run(main())
```

API method names can be called in snake_case (`get_me`) or the documented camelCase (`getMe`). The client also supports `await bot.call("methodName", {...})`.

## Polling

```python
import asyncio
from balekit import BaleClient, polling

async def main():
    async with BaleClient("YOUR_BALE_TOKEN") as bot:
        async for update in polling(bot, timeout=30):
            print(update)

asyncio.run(main())
```

The polling generator advances the offset after the consumer resumes from each yielded update. The consumer should finish processing an update before requesting the next one.

## Uploading a file

```python
from balekit import BaleClient, InputFile

# inside an async function:
await bot.send_document(
    chat_id=123456789,
    document=InputFile("report.pdf"),
    caption="گزارش",
)
```

A string passed as `photo`, `document`, etc. is sent as a Bale `file_id` or URL. Use `InputFile` for a local upload.

## Business API

The official documentation describes a separate base path for Business API methods. BaleKit currently permits only the seven methods documented for that endpoint:

- `getMe`
- `sendMessage`
- `forwardMessage`
- `sendPhoto`
- `sendVideo`
- `sendAudio`
- `sendDocument`

Use the `business=True` option:

```python
await bot.call("sendMessage", {"chat_id": 123, "text": "سلام"}, business=True)
```

Business API media parameters currently accept an existing Bale `file_id` only. URL-based media and multipart uploads are rejected, matching the documented Business API restrictions. Successful results use the same typed conversion as regular Bot API methods.

## Webhook

The low-level API is available immediately:

```python
await bot.set_webhook(url="https://example.com/bale")
await bot.get_webhook_info()
await bot.delete_webhook()
```

BaleKit does not run an HTTP server for webhook delivery yet; the application must provide the HTTPS endpoint and pass received update JSON to its own handlers.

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
- [ ] Stickers, media groups and payment helpers with typed payloads

## Scope note

This Python package targets the **Bale Bot HTTP API** documented in the supplied reference, including bot methods, updates, files, stickers, payments and the documented business API path. The Mini App browser-side JavaScript SDK is a separate frontend SDK; BaleKit will model bot-side Mini App objects/data, but will not reimplement the browser JavaScript runtime in Python.
