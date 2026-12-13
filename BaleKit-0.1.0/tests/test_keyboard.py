import pytest


from balekit.types import (
    WebAppInfo,
    CopyTextButton,
    KeyboardButton,
    ReplyKeyboardMarkup,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardRemove,
    Message,
)


def test_web_app_info():
    web_app = WebAppInfo.from_dict({
        "url": "https://example.com"
    })

    assert web_app.url == "https://example.com"


def test_copy_text_button():
    button = CopyTextButton.from_dict({
        "text": "متن قابل کپی"
    })

    assert button.text == "متن قابل کپی"


def test_keyboard_button():
    button = KeyboardButton.from_dict({
        "text": "ارسال شماره تماس",
        "request_contact": True,
    })

    assert button.text == "ارسال شماره تماس"
    assert button.request_contact is True


def test_keyboard_button_web_app():
    button = KeyboardButton.from_dict({
        "text": "باز کردن برنامه",
        "web_app": {
            "url": "https://example.com"
        }
    })

    assert isinstance(button.web_app, WebAppInfo)
    assert button.web_app.url == "https://example.com"


def test_reply_keyboard_markup():
    keyboard = ReplyKeyboardMarkup.from_dict({
        "keyboard": [
            [
                {"text": "شروع"},
                {"text": "راهنما"},
            ],
            [
                "درباره ما"
            ]
        ]
    })

    assert isinstance(keyboard.keyboard[0][0], KeyboardButton)
    assert keyboard.keyboard[0][0].text == "شروع"
    assert keyboard.keyboard[1][0] == "درباره ما"


def test_inline_keyboard_button():
    button = InlineKeyboardButton.from_dict({
        "text": "مشاهده سایت",
        "url": "https://example.com",
    })

    assert button.text == "مشاهده سایت"
    assert button.url == "https://example.com"


def test_inline_keyboard_callback():
    button = InlineKeyboardButton.from_dict({
        "text": "تأیید",
        "callback_data": "confirm",
    })

    assert button.callback_data == "confirm"


def test_inline_keyboard_web_app_and_copy_text():
    web_button = InlineKeyboardButton.from_dict({
        "text": "برنامه",
        "web_app": {
            "url": "https://example.com"
        }
    })

    copy_button = InlineKeyboardButton.from_dict({
        "text": "کپی",
        "copy_text": {
            "text": "متن نمونه"
        }
    })

    assert isinstance(web_button.web_app, WebAppInfo)
    assert isinstance(copy_button.copy_text, CopyTextButton)
    assert copy_button.copy_text.text == "متن نمونه"


def test_inline_keyboard_markup():
    keyboard = InlineKeyboardMarkup.from_dict({
        "inline_keyboard": [
            [
                {
                    "text": "تأیید",
                    "callback_data": "yes"
                },
                {
                    "text": "لغو",
                    "callback_data": "no"
                }
            ]
        ]
    })

    assert isinstance(keyboard.inline_keyboard[0][0], InlineKeyboardButton)
    assert keyboard.inline_keyboard[0][0].callback_data == "yes"


def test_reply_keyboard_remove():
    keyboard = ReplyKeyboardRemove.from_dict({
        "remove_keyboard": True
    })

    assert keyboard.remove_keyboard is True


def test_message_reply_markup_conversion():
    message = Message.from_dict({
        "message_id": 20,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private"
        },
        "reply_markup": {
            "inline_keyboard": [
                [
                    {
                        "text": "تأیید",
                        "callback_data": "confirm"
                    }
                ]
            ]
        }
    })

    assert isinstance(message.reply_markup, InlineKeyboardMarkup)
    assert message.reply_markup.inline_keyboard[0][0].callback_data == "confirm"


def test_keyboard_serialization():
    keyboard = InlineKeyboardMarkup.from_dict({
        "inline_keyboard": [
            [
                {
                    "text": "سایت",
                    "url": "https://example.com"
                }
            ]
        ]
    })

    result = keyboard.to_dict()

    assert result["inline_keyboard"][0][0]["text"] == "سایت"
    assert result["inline_keyboard"][0][0]["url"] == "https://example.com"


def test_inline_keyboard_button_rejects_multiple_actions():
    with pytest.raises(ValueError, match="only one"):
        InlineKeyboardButton(
            text="Click",
            url="https://example.com",
            callback_data="click",
        )


@pytest.mark.parametrize("callback_data", ["", "x" * 65, "سلام" * 17])
def test_inline_keyboard_button_rejects_invalid_callback_data_size(callback_data):
    with pytest.raises(ValueError, match="UTF-8 bytes"):
        InlineKeyboardButton(text="Click", callback_data=callback_data)


def test_copy_text_button_rejects_invalid_length():
    with pytest.raises(ValueError, match="1 to 256"):
        CopyTextButton(text="")
