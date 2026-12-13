
from balekit.types import (
    MessageId,
    ResponseParameters,
    WebhookInfo,
    Invoice,
    LabeledPrice,
    ForumTopic,
)


def test_message_id():
    obj = MessageId.from_dict({
        "message_id": 123
    })

    assert isinstance(obj, MessageId)
    assert obj.message_id == 123
    assert obj.to_dict() == {"message_id": 123}


def test_response_parameters():
    obj = ResponseParameters.from_dict({
        "retry_after": 15
    })

    assert isinstance(obj, ResponseParameters)
    assert obj.retry_after == 15
    assert obj.to_dict() == {"retry_after": 15}


def test_response_parameters_without_retry():
    obj = ResponseParameters.from_dict({})

    assert obj.retry_after is None
    assert obj.to_dict() == {}


def test_webhook_info():
    obj = WebhookInfo.from_dict({
        "url": "https://example.com/webhook"
    })

    assert isinstance(obj, WebhookInfo)
    assert obj.url == "https://example.com/webhook"
    assert obj.to_dict() == {
        "url": "https://example.com/webhook"
    }


def test_invoice():
    obj = Invoice.from_dict({
        "title": "Book",
        "description": "Python Book",
        "total_amount": 250000
    })

    assert isinstance(obj, Invoice)
    assert obj.title == "Book"
    assert obj.description == "Python Book"
    assert obj.total_amount == 250000

    assert obj.to_dict() == {
        "title": "Book",
        "description": "Python Book",
        "total_amount": 250000
    }


def test_labeled_price():
    obj = LabeledPrice.from_dict({
        "label": "Python Book",
        "amount": 250000
    })

    assert isinstance(obj, LabeledPrice)
    assert obj.label == "Python Book"
    assert obj.amount == 250000

    assert obj.to_dict() == {
        "label": "Python Book",
        "amount": 250000
    }


def test_unknown_fields_preserved():
    obj = Invoice.from_dict({
        "title": "Book",
        "description": "Python Book",
        "total_amount": 250000,
        "extra_field": "test"
    })

    assert obj.extra_data["extra_field"] == "test"
    assert obj.to_dict()["extra_field"] == "test"



def test_forum_topic():
    obj = ForumTopic.from_dict({
        "message_thread_id": 321,
        "name": "پشتیبانی",
    })

    assert isinstance(obj, ForumTopic)
    assert obj.message_thread_id == 321
    assert obj.name == "پشتیبانی"
    assert obj.to_dict() == {
        "message_thread_id": 321,
        "name": "پشتیبانی",
    }
