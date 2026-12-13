
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO
from io import TextIOBase

@dataclass
class InputFile:
    """
    Represents a file to upload using multipart/form-data.

    Supported sources:
        - File path
        - Bytes
        - Binary file object
    """

    source: str | Path | bytes | BinaryIO
    filename: str | None = None
    content_type: str = "application/octet-stream"

    def __post_init__(self) -> None:
        if self.filename is not None:
            if not isinstance(self.filename, str) or not self.filename.strip():
                raise ValueError("filename must be a non-empty string.")

        if not isinstance(self.content_type, str) or not self.content_type.strip():
            raise ValueError("content_type must be a non-empty string.")

        if isinstance(self.source, (str, Path)):
            path = Path(self.source)

            if not path.exists():
                raise FileNotFoundError(f"File not found: {path}")

            if not path.is_file():
                raise ValueError(f"Not a file: {path}")

    
    def open(self) -> tuple[bytes | BinaryIO, str, bool]:
        """
        Return:
            content: File content or binary stream
            filename: Upload filename
            should_close: Whether BaleKit owns the opened stream
        """

        if isinstance(self.source, (str, Path)):
            path = Path(self.source)

            return (
                path.open("rb"),
                self.filename or path.name,
                True
            )

        if isinstance(self.source, bytes):
            return (
                self.source,
                self.filename or "upload.bin",
                False
            )

        if isinstance(self.source, TextIOBase):
            raise TypeError("source must be a binary file object.")

        if not callable(getattr(self.source, "read", None)):
            raise TypeError(
                "source must be a path, bytes or binary file object."
            )

        if getattr(self.source, "closed", False):
            raise ValueError("File object is closed.")

        filename = self.filename
        if filename is None:
            filename = getattr(self.source, "name", None)

        if isinstance(filename, Path):
            filename = filename.name

        if not isinstance(filename, str) or not filename.strip():
            filename = "upload.bin"

        return (
            self.source,
            filename,
            False
        )
