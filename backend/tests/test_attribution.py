
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.attribution import calculate_last_click_attribution


def make_event(event_id, event_type, user_id, campaign_id, minutes, value=0):
    return SimpleNamespace(
        id=minutes,
        event_id=event_id,
        event_type=event_type,
        user_id=user_id,
        campaign_id=campaign_id,
        conversion_value=value,
        created_at=datetime.now(timezone.utc) + timedelta(minutes=minutes)
    )


def test_last_click_gets_conversion_credit():
    events = [
        make_event("click_1", "click", "user_123", 1, 1),
        make_event("click_2", "click", "user_123", 2, 2),
        make_event("conversion_1", "conversion", "user_123", 3, 3, 50)
    ]

    results = calculate_last_click_attribution(events)

    assert len(results) == 1
    assert results[0]["attributed_campaign_id"] == 2
    assert results[0]["attributed_click_event_id"] == "click_2"
    assert results[0]["conversion_value"] == 50


def test_conversion_without_click_is_unattributed():
    events = [
        make_event("conversion_1", "conversion", "user_123", 1, 1, 50)
    ]

    results = calculate_last_click_attribution(events)

    assert results[0]["attributed_campaign_id"] is None


def test_users_are_attributed_independently():
    events = [
        make_event("click_1", "click", "user_123", 1, 1),
        make_event("click_2", "click", "user_456", 2, 2),
        make_event("conversion_1", "conversion", "user_123", 3, 3, 50),
        make_event("conversion_2", "conversion", "user_456", 4, 4, 75)
    ]

    results = calculate_last_click_attribution(events)

    assert results[0]["attributed_campaign_id"] == 1
    assert results[1]["attributed_campaign_id"] == 2
