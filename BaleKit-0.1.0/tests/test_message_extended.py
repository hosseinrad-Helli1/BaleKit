
from balekit.types import (
    Message,
    Sticker,
    Invoice,
    SuccessfulPayment,
    WebAppData,
    ForumTopicCreated,
)


def test_sticker_conversion():
    sticker = Sticker.from_dict({
        "file_id": "file123",
        "file_unique_id": "unique123",
        "type": "regular",
        "width": 512,
        "height": 512,
        "file_size": 12000,
    })

    assert sticker.type == "regular"
    assert sticker.width == 512
    assert sticker.file_size == 12000


def test_successful_payment_conversion():
    payment = SuccessfulPayment.from_dict({
        "currency": "IRR",
        "total_amount": 250000,
        "invoice_payload": "order123",
        "telegram_payment_charge_id": "charge123",
        "provider_payment_charge_id": "provider123",
    })

    assert payment.currency == "IRR"
    assert payment.total_amount == 250000
    assert payment.invoice_payload == "order123"


def test_web_app_data_conversion():
    data = WebAppData.from_dict({
        "data": '{"name": "Ali"}'
    })

    assert data.data == '{"name": "Ali"}'


def test_message_with_sticker():
    message = Message.from_dict({
        "message_id": 10,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "sticker": {
            "file_id": "file123",
            "file_unique_id": "unique123",
            "type": "regular",
            "width": 512,
            "height": 512,
        },
    })

    assert isinstance(message.sticker, Sticker)
    assert message.sticker.file_id == "file123"


def test_message_with_invoice():
    message = Message.from_dict({
        "message_id": 11,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "invoice": {
            "title": "Book",
            "description": "Python Book",
            "total_amount": 250000,
        },
    })

    assert isinstance(message.invoice, Invoice)
    assert message.invoice.title == "Book"


def test_message_with_successful_payment():
    message = Message.from_dict({
        "message_id": 12,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "successful_payment": {
            "currency": "IRR",
            "total_amount": 250000,
            "invoice_payload": "order123",
            "telegram_payment_charge_id": "charge123",
            "provider_payment_charge_id": "provider123",
        },
    })

    assert isinstance(message.successful_payment, SuccessfulPayment)
    assert message.successful_payment.total_amount == 250000


def test_message_with_web_app_data():
    message = Message.from_dict({
        "message_id": 13,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "web_app_data": {
            "data": "hello",
        },
    })

    assert isinstance(message.web_app_data, WebAppData)
    assert message.web_app_data.data == "hello"



def test_message_with_forum_topic_fields():
    message = Message.from_dict({
        "message_id": 14,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "group",
        },
        "message_thread_id": 321,
        "forum_topic_created": {
            "name": "پشتیبانی",
            "icon_color": 7322096,
        },
    })

    assert message.message_thread_id == 321
    assert isinstance(message.forum_topic_created, ForumTopicCreated)
    assert message.forum_topic_created.extra_data == {
        "name": "پشتیبانی",
        "icon_color": 7322096,
    }
    assert message.to_dict()["forum_topic_created"] == {
        "name": "پشتیبانی",
        "icon_color": 7322096,
    }
