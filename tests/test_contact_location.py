
from balenex.types import Contact, Location, Message


def test_contact_model():
    contact = Contact.from_dict({
        "phone_number": "09123456789",
        "first_name": "Ali",
        "last_name": "Ahmadi",
        "user_id": 123456,
    })

    assert contact.phone_number == "09123456789"
    assert contact.first_name == "Ali"
    assert contact.last_name == "Ahmadi"
    assert contact.user_id == 123456


def test_contact_optional_fields():
    contact = Contact.from_dict({
        "phone_number": "09123456789",
        "first_name": "Ali",
    })

    assert contact.last_name is None
    assert contact.user_id is None


def test_location_model():
    location = Location.from_dict({
        "longitude": 51.3890,
        "latitude": 35.6892,
    })

    assert location.longitude == 51.3890
    assert location.latitude == 35.6892


def test_message_contact_conversion():
    message = Message.from_dict({
        "message_id": 10,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "contact": {
            "phone_number": "09123456789",
            "first_name": "Ali",
        },
    })

    assert isinstance(message.contact, Contact)
    assert message.contact.first_name == "Ali"


def test_message_location_conversion():
    message = Message.from_dict({
        "message_id": 11,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "location": {
            "longitude": 51.3890,
            "latitude": 35.6892,
        },
    })

    assert isinstance(message.location, Location)
    assert message.location.latitude == 35.6892


def test_message_contact_location_serialization():
    message = Message.from_dict({
        "message_id": 12,
        "date": 1700000000,
        "chat": {
            "id": 123,
            "type": "private",
        },
        "contact": {
            "phone_number": "09123456789",
            "first_name": "Ali",
        },
        "location": {
            "longitude": 51.3890,
            "latitude": 35.6892,
        },
    })

    result = message.to_dict()

    assert result["contact"]["phone_number"] == "09123456789"
    assert result["location"]["longitude"] == 51.3890
