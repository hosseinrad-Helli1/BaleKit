
from io import BytesIO, StringIO

import pytest

from balenex.files import InputFile


def test_input_file_from_path(tmp_path):
    path = tmp_path / "test.txt"
    path.write_bytes(b"Hello BaleNex")

    file = InputFile(path)
    content, filename, should_close = file.open()

    try:
        assert content.read() == b"Hello BaleNex"
        assert filename == "test.txt"
        assert should_close is True
    finally:
        content.close()


def test_input_file_from_bytes():
    file = InputFile(
        source=b"Hello BaleNex",
        filename="test.txt"
    )

    content, filename, should_close = file.open()

    assert content == b"Hello BaleNex"
    assert filename == "test.txt"
    assert should_close is False


def test_input_file_from_binary_stream():
    stream = BytesIO(b"Hello BaleNex")

    file = InputFile(stream)
    content, filename, should_close = file.open()

    assert content is stream
    assert content.read() == b"Hello BaleNex"
    assert filename == "upload.bin"
    assert should_close is False

    assert not stream.closed
    stream.close()


def test_input_file_custom_filename():
    file = InputFile(
        source=b"data",
        filename="custom.pdf"
    )

    content, filename, should_close = file.open()

    assert filename == "custom.pdf"


def test_file_not_found(tmp_path):
    path = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        InputFile(path)


def test_directory_is_not_file(tmp_path):
    with pytest.raises(ValueError):
        InputFile(tmp_path)


def test_empty_filename():
    with pytest.raises(ValueError):
        InputFile(b"data", filename="")


def test_empty_content_type():
    with pytest.raises(ValueError):
        InputFile(b"data", content_type="")


def test_text_stream_rejection():
    stream = StringIO("Hello BaleNex")

    file = InputFile(stream)

    with pytest.raises(TypeError):
        file.open()
