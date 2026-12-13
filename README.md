# BaleKit

**BaleKit** is an async-first Python library for the [Bale Bot API](https://docs.bale.ai/).

The current package is version **0.1.0**. It provides an asynchronous HTTP client, typed core objects, file upload/download support, and a long-polling primitive. It does not yet provide typed wrappers for every documented Bale API method or a built-in webhook server.

## Requirements

- Python 3.10 or newer
- HTTPX (installed automatically)

## Install from source

Clone the repository and enter the package directory:

```bash
git clone https://github.com/hosseinrad-Helli1/BaleKit.git
cd BaleKit/BaleKit-0.1.0
python -m pip install .
```

For development and tests:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

## Quick start

```python
import asyncio
from balekit import BaleClient

async def main():
    async with BaleClient("YOUR_BALE_TOKEN") as bot:
        me = await bot.get_me()
        print(me)

        message = await bot.send_message(
            chat_id=123456789,
            text="سلام از BaleKit",
        )
        print(message)

asyncio.run(main())
```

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

The polling generator yields typed `Update` objects. It advances the offset after the consumer resumes from each yielded update, so finish processing an update before requesting the next one.

## File uploads

```python
from balekit import InputFile

# inside an async function, with an open BaleClient named bot:
await bot.send_document(
    chat_id=123456789,
    document=InputFile("report.pdf"),
    caption="گزارش",
)
```

Use `InputFile` for local uploads. A string passed as a media parameter is treated as a Bale file ID or URL.

## API access

Methods are available dynamically in snake_case or Bale's camelCase form:

```python
await bot.get_me()
await bot.send_message(chat_id=123, text="Hello")
await bot.call("sendMessage", {"chat_id": 123, "text": "Hello"})
```

See [the package README](BaleKit-0.1.0/README.md) for additional details and current implementation scope.

## Development status

BaleKit 0.1.0 focuses on a reliable foundation. Dedicated typed wrappers, additional API models, dispatcher/filters, and webhook-server integration remain future work.

## License

[MIT](BaleKit-0.1.0/LICENSE)
