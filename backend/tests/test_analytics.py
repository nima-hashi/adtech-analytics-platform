from types import SimpleNamespace

from app.analytics import calculate_campaign_metrics


def test_calculate_campaign_metrics():
    events = [
        SimpleNamespace(event_type="impression", conversion_value=0),
        SimpleNamespace(event_type="impression", conversion_value=0),
        SimpleNamespace(event_type="impression", conversion_value=0),
        SimpleNamespace(event_type="impression", conversion_value=0),
        SimpleNamespace(event_type="click", conversion_value=0),
        SimpleNamespace(event_type="click", conversion_value=0),
        SimpleNamespace(event_type="conversion", conversion_value=50),
    ]

    metrics = calculate_campaign_metrics(events)

    assert metrics["impressions"] == 4
    assert metrics["clicks"] == 2
    assert metrics["conversions"] == 1
    assert metrics["ctr"] == 50.0
    assert metrics["conversion_rate"] == 50.0
    assert metrics["conversion_value"] == 50.0


def test_metrics_with_zero_impressions():
    events = [
        SimpleNamespace(event_type="click", conversion_value=0),
        SimpleNamespace(event_type="conversion", conversion_value=25),
    ]

    metrics = calculate_campaign_metrics(events)

    assert metrics["impressions"] == 0
    assert metrics["clicks"] == 1
    assert metrics["conversions"] == 1
    assert metrics["ctr"] == 0
    assert metrics["conversion_rate"] == 100.0


def test_metrics_with_no_events():
    events = []

    metrics = calculate_campaign_metrics(events)

    assert metrics["impressions"] == 0
    assert metrics["clicks"] == 0
    assert metrics["conversions"] == 0
    assert metrics["ctr"] == 0
    assert metrics["conversion_rate"] == 0
    assert metrics["conversion_value"] == 0