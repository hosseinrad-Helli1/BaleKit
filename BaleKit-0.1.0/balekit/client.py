from __future__ import annotations

import json
import re
from collections.abc import Mapping
from typing import Any
from urllib.parse import quote

import httpx

from .exceptions import BaleAPIError, BaleNetworkError, BaleResponseError
from .files import InputFile

from .types.base import TelegramObject, _serialize_value
from .types.chat import ChatFullInfo
from .types.chat_member import ChatMember
from .types.user import User
from .types.message import Message
from .types.media import File
from .types.misc import MessageId, WebhookInfo
from .types.update import Update
from .types.forum_topic import ForumTopic

from dataclasses import dataclass


@dataclass(frozen=True)
class ResultSpec:
    model: type[TelegramObject] | None = None
    is_list: bool = False
    allow_bool: bool = False
    result_type: type | tuple[type, ...] | None = None


RESULT_REGISTRY = {
    # Basic methods
    "getMe": ResultSpec(User),
    "getChat": ResultSpec(ChatFullInfo),
    "getChatMember": ResultSpec(ChatMember),
    "getChatAdministrators": ResultSpec(ChatMember, is_list=True),
    "createForumTopic": ResultSpec(ForumTopic),

    # Updates
    "getUpdates": ResultSpec(Update, is_list=True),

    # Messages
    "sendMessage": ResultSpec(Message),
    "forwardMessage": ResultSpec(Message),
    "copyMessage": ResultSpec(MessageId),
    "deleteMessage": ResultSpec(result_type=bool),

    # Media
    "sendPhoto": ResultSpec(Message),
    "sendAudio": ResultSpec(Message),
    "sendDocument": ResultSpec(Message),
    "sendVideo": ResultSpec(Message),
    "sendAnimation": ResultSpec(Message),
    "sendVoice": ResultSpec(Message),
    "sendMediaGroup": ResultSpec(Message, is_list=True),

    # Other message methods
    "sendLocation": ResultSpec(Message),
    "sendContact": ResultSpec(Message),

    # Files
    "getFile": ResultSpec(File),

    # Webhook
    "getWebhookInfo": ResultSpec(WebhookInfo),

    # Editing messages
    "editMessageText": ResultSpec(Message, allow_bool=True),
    "editMessageCaption": ResultSpec(Message, allow_bool=True),
    "editMessageReplyMarkup": ResultSpec(Message, allow_bool=True),

    # Webhook
    "setWebhook": ResultSpec(result_type=bool),
    "deleteWebhook": ResultSpec(result_type=bool),

    # Chat actions and callbacks
    "sendChatAction": ResultSpec(result_type=bool),
    "answerCallbackQuery": ResultSpec(result_type=bool),
    "askReview": ResultSpec(result_type=bool),

    # Chat management
    "banChatMember": ResultSpec(result_type=bool),
    "unbanChatMember": ResultSpec(result_type=bool),
    "promoteChatMember": ResultSpec(result_type=bool),
    "setChatPhoto": ResultSpec(result_type=bool),
    "leaveChat": ResultSpec(result_type=bool),
    "getChatMembersCount": ResultSpec(result_type=int),

    # Stickers
    "uploadStickerFile": ResultSpec(File),
    "createNewStickerSet": ResultSpec(result_type=bool),
    "addStickerToSet": ResultSpec(result_type=bool),

    # Payments
    "sendInvoice": ResultSpec(Message),
    "createInvoiceLink": ResultSpec(result_type=str),
    "answerPreCheckoutQuery": ResultSpec(result_type=bool),
}

RESULT_REGISTRY_BY_CASEFOLD = {
    name.casefold(): spec
    for name, spec in RESULT_REGISTRY.items()
}

class BaleClient:
    """Low-level asynchronous client for the official Bale Bot API."""

    API_BASE = "https://tapi.bale.ai"
    FILE_BASE = "https://tapi.bale.ai/file"
    BUSINESS_METHODS = frozenset({
        "getme", "sendmessage", "forwardmessage", "sendphoto",
        "sendvideo", "sendaudio", "senddocument",
    })

    def __init__(
        self,
        token: str,
        *,
        base_url: str | None = None,
        timeout: float = 40.0,
        proxy: str | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if not isinstance(token, str) or not token.strip():
            raise ValueError("A non-empty Bale bot token is required.")
        self.token = token.strip()
        self.base_url = (base_url or self.API_BASE).rstrip("/")
        self.timeout = timeout
        self._owns_client = http_client is None
        self._http = http_client or httpx.AsyncClient(timeout=timeout, proxy=proxy)
        self._closed = False

    def _endpoint(self, method: str, business: bool = False) -> str:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", method):
            raise ValueError("Invalid API method name.")
        section = "/business" if business else ""
        return f"{self.base_url}{section}/bot{self.token}/{method}"
    
    def _ensure_open(self) -> None:
        if self._closed:
            raise RuntimeError(
                "BaleClient is closed and cannot be used."
            )

    @staticmethod
    def _query_value(value: Any) -> Any:
        """Encode values in the form expected by Bale query-string parameters."""
        if value is None:
            return None
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (Mapping, list, tuple)):
            return json.dumps(value, ensure_ascii=False)
        return value

    @staticmethod
    def _multipart_value(value: Any) -> str:
        if isinstance(value, (dict, list, tuple)) or value is None:
            return json.dumps(value, ensure_ascii=False)
        if isinstance(value, bool):
            return "true" if value else "false"
        return str(value)

    @staticmethod
    def _store_upload(
        input_file: InputFile,
        field_name: str,
        files: dict,
        upload_handles: list
    ) -> None:
        content, filename, should_close = input_file.open()

        if should_close:
            upload_handles.append(content)

        files[field_name] = (
            filename,
            content,
            input_file.content_type
        )

    def _extract_nested_files(
        self,
        value: Any,
        files: dict,
        upload_handles: list
    ) -> Any:
        if isinstance(value, InputFile):
            index = 0

            while f"balekit_attach_{index}" in files:
                index += 1

            attach_name = f"balekit_attach_{index}"

            self._store_upload(
                value,
                attach_name,
                files,
                upload_handles
            )

            return f"attach://{attach_name}"

        if isinstance(value, Mapping):
            return {
                key: self._extract_nested_files(
                    item,
                    files,
                    upload_handles
                )
                for key, item in value.items()
            }

        if isinstance(value, (list, tuple)):
            return [
                self._extract_nested_files(
                    item,
                    files,
                    upload_handles
                )
                for item in value
            ]

        return value

    @staticmethod
    def _convert_result(method: str, result: Any) -> Any:
        spec = RESULT_REGISTRY_BY_CASEFOLD.get(method.casefold())

        if spec is None:
            return result

        # Accept boolean responses when explicitly allowed.
        if spec.allow_bool and type(result) is bool:
            return result

        # Validate primitive response types.
        if spec.result_type is not None:
            allowed_types = spec.result_type

            if not isinstance(allowed_types, tuple):
                allowed_types = (allowed_types,)

            if type(result) in allowed_types:
                return result

        # Methods without a model return their raw result
        # only when no specific response type was declared.
        if spec.model is None:
            if spec.result_type is not None or spec.allow_bool:
                raise BaleResponseError(
                    f"{method} returned an invalid response type."
                )
            return result

        # Convert list responses.
        if spec.is_list:
            if not isinstance(result, list):
                raise BaleResponseError(
                    f"{method} returned an invalid list."
                )

            try:
                return [
                    spec.model.from_dict(item)
                    for item in result
                ]
            except (TypeError, ValueError) as exc:
                raise BaleResponseError(
                    f"Invalid model data returned by {method}."
                ) from exc

        # Convert a single model response.
        if not isinstance(result, Mapping):
            raise BaleResponseError(
                f"{method} returned an invalid object."
            )

        try:
            return spec.model.from_dict(result)
        except (TypeError, ValueError) as exc:
            raise BaleResponseError(
                f"Invalid model data returned by {method}."
            ) from exc

    
    async def call(
        self,
        method: str,
        params: Mapping[str, Any] | None = None,
        *,
        http_method: str = "POST",
        business: bool = False,
    ) -> Any:
        """Call an API method and convert its response when possible."""

        self._ensure_open()

        if not isinstance(method, str):
            raise TypeError("method must be a string.")

        if not isinstance(params, (Mapping, type(None))):
            raise TypeError("params must be a mapping or None.")

        if not isinstance(http_method, str):
            raise TypeError("http_method must be a string.")

        if not isinstance(business, bool):
            raise TypeError("business must be a bool.")

        
        verb = http_method.upper()

        if verb not in {"GET", "POST"}:
            raise ValueError(
                "Bale Bot API supports GET and POST requests."
            )

        if business and method.casefold() not in self.BUSINESS_METHODS:
            raise ValueError(
                f"{method} is not documented as a Bale Business API method."
            )

        values = {
            key: (
                value
                if isinstance(value, InputFile)
                else _serialize_value(value)
            )
            for key, value in dict(params or {}).items()
        }

        files = {}
        upload_handles = []

        try:
            for key, value in list(values.items()):
                if isinstance(value, InputFile):
                    self._store_upload(
                        value,
                        key,
                        files,
                        upload_handles
                    )
                    del values[key]
                else:
                    values[key] = self._extract_nested_files(
                        value,
                        files,
                        upload_handles
                    )

            if files and verb != "POST":
                raise ValueError(
                    "File uploads require POST requests."
                )

            if business and files:
                raise ValueError(
                    "Bale Business API does not support multipart file uploads."
                )

            if business:
                media_fields = {
                    "sendphoto": "photo",
                    "sendvideo": "video",
                    "sendaudio": "audio",
                    "senddocument": "document",
                }
                media_field = media_fields.get(method.casefold())
                media_value = values.get(media_field) if media_field else None
                if (
                    isinstance(media_value, str)
                    and media_value.strip().lower().startswith(
                        ("http://", "https://", "attach://")
                    )
                ):
                    raise ValueError(
                        "Bale Business API supports media by file_id only; URLs are not supported."
                    )

            url = self._endpoint(method, business=business)

            try:
                if files:
                    data = {
                        key: self._multipart_value(value)
                        for key, value in values.items()
                    }

                    response = await self._http.request(
                        verb,
                        url,
                        data=data,
                        files=files
                    )

                elif verb == "GET":
                    query_values = {
                        key: self._query_value(value)
                        for key, value in values.items()
                        if value is not None
                    }
                    response = await self._http.get(
                        url,
                        params=query_values
                    )

                else:
                    response = await self._http.post(
                        url,
                        json=values
                    )

            except httpx.HTTPError as exc:
                raise BaleNetworkError(str(exc)) from exc

            try:
                payload = response.json()

            except ValueError as exc:
                raise BaleResponseError(
                    "Bale returned non-JSON data "
                    f"(HTTP {response.status_code})."
                ) from exc

            if (
                not isinstance(payload, dict)
                or type(payload.get("ok")) is not bool
            ):
                raise BaleResponseError(
                    "Bale returned an unexpected response structure."
                )

            if payload["ok"] is False:
                error_code = payload.get("error_code")
                if type(error_code) is not int:
                    raise BaleResponseError(
                        "Bale returned an API error without a valid integer error_code."
                    )

                description = payload.get("description")
                if description is None:
                    description = "Unknown API error"
                elif not isinstance(description, str):
                    raise BaleResponseError(
                        "Bale returned an API error with an invalid description."
                    )

                parameters = payload.get("parameters")
                if parameters is not None and not isinstance(parameters, Mapping):
                    raise BaleResponseError(
                        "Bale returned API error parameters in an invalid format."
                    )

                raise BaleAPIError(
                    description=description,
                    error_code=error_code,
                    parameters=dict(parameters) if parameters is not None else None,
                    method=method,
                )

            if not response.is_success:
                raise BaleResponseError(
                    f"Bale returned HTTP {response.status_code} "
                    "with a successful API payload."
                )

            if "result" not in payload:
                raise BaleResponseError(
                    "Bale returned a successful response without a result field."
                )

            result = payload["result"]

            return self._convert_result(method, result)

        finally:
            for handle in upload_handles:
                handle.close()


    
    async def get_file_bytes(self, file_path: str) -> bytes:
        """Download a file using the file_path returned by getFile."""

        self._ensure_open()

        if not isinstance(file_path, str) or not file_path.strip():
            raise ValueError(
                "file_path must be a non-empty string."
            )

        safe_path = quote(
            file_path.lstrip("/"),
            safe="/"
        )

        file_base = f"{self.base_url}/file"
        url = f"{file_base}/bot{self.token}/{safe_path}"

        try:
            response = await self._http.get(url)
        except httpx.HTTPError as exc:
            raise BaleNetworkError(str(exc)) from exc

        if not response.is_success:
            raise BaleResponseError(
                f"Bale file server returned HTTP {response.status_code}."
            )

        return response.content


    async def close(self) -> None:
        if not self._closed and self._owns_client:
            await self._http.aclose()
        self._closed = True

    async def __aenter__(self) -> "BaleClient":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        await self.close()

    
    def __getattr__(self, name: str):
        """Expose API methods dynamically in camelCase or snake_case."""

        if name.startswith("_"):
            raise AttributeError(name)

        method = name if any(c.isupper() for c in name) else re.sub(
            r"_([a-z])",
            lambda match: match.group(1).upper(),
            name
        )

        async def api_method(
            *args,
            business=False,
            http_method="POST",
            **kwargs
        ):
            # Allow passing a parameter dictionary as the only positional argument.
            if len(args) > 1:
                raise TypeError(
                    "API methods accept at most one positional argument."
                )

            if args:
                if not isinstance(args[0], Mapping):
                    raise TypeError(
                        "The positional argument must be a mapping."
                    )

                params = dict(args[0])

                duplicated = set(params).intersection(kwargs)
                if duplicated:
                    names = ", ".join(sorted(duplicated))
                    raise TypeError(
                        f"Duplicate API parameters: {names}"
                    )

                params.update(kwargs)
            else:
                params = kwargs

            if not isinstance(business, bool):
                raise TypeError("business must be a bool.")

            return await self.call(
                method,
                params,
                http_method=http_method,
                business=business
)

        api_method.__name__ = name
        api_method.__qualname__ = f"BaleClient.{name}"

        return api_method
