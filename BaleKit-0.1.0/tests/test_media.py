
from balekit.types import (
    PhotoSize,
    Animation,
    Audio,
    Document,
    Video,
    Voice,
    File,
    Message,
)


def test_photo_size():
    photo = PhotoSize.from_dict({
        "file_id": "photo_1",
        "file_unique_id": "unique_1",
        "width": 800,
        "height": 600,
        "file_size": 50000,
    })

    assert photo.width == 800
    assert photo.height == 600


def test_animation_nested_thumbnail():
    animation = Animation.from_dict({
        "file_id": "anim_1",
        "file_unique_id": "unique_1",
        "width": 320,
        "height": 240,
        "duration": 5,
        "thumbnail": {
            "file_id": "thumb_1",
            "file_unique_id": "thumb_unique",
            "width": 100,
            "height": 100,
        },
    })

    assert isinstance(animation.thumbnail, PhotoSize)
    assert animation.thumbnail.width == 100


def test_audio():
    audio = Audio.from_dict({
        "file_id": "audio_1",
        "file_unique_id": "unique_1",
        "duration": 120,
        "title": "Music",
    })

    assert audio.duration == 120
    assert audio.title == "Music"


def test_document():
    document = Document.from_dict({
        "file_id": "doc_1",
        "file_unique_id": "unique_1",
        "file_name": "notes.pdf",
        "mime_type": "application/pdf",
    })

    assert document.file_name == "notes.pdf"


def test_video():
    video = Video.from_dict({
        "file_id": "video_1",
        "file_unique_id": "unique_1",
        "width": 1920,
        "height": 1080,
        "duration": 60,
    })

    assert video.width == 1920
    assert video.duration == 60


def test_voice():
    voice = Voice.from_dict({
        "file_id": "voice_1",
        "file_unique_id": "unique_1",
    })

    assert voice.file_id == "voice_1"


def test_file():
    file = File.from_dict({
        "file_id": "file_1",
        "file_unique_id": "unique_1",
        "file_size": 1000,
        "file_path": "documents/file.pdf",
    })

    assert file.file_path == "documents/file.pdf"
    assert file.file_size == 1000


def test_message_media_conversion():
    message = Message.from_dict({
        "message_id": 10,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "document": {
            "file_id": "doc_1",
            "file_unique_id": "unique_1",
            "file_name": "test.pdf",
        },
        "photo": [
            {
                "file_id": "photo_1",
                "file_unique_id": "photo_unique",
                "width": 800,
                "height": 600,
            }
        ],
    })

    assert isinstance(message.document, Document)
    assert isinstance(message.photo[0], PhotoSize)
    assert message.document.file_name == "test.pdf"
