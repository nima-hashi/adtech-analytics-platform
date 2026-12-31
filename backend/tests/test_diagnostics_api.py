
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, engine


client = TestClient(app)


def setup_function():
    """Reset the database before each test."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_data_quality_diagnostics():

    # 1. Create a client.
    client_response = client.post(
        "/api/clients",
        json={
            "name": "Test Agency",
            "industry": "E-commerce"
        }
    )

    client_id = client_response.json()["id"]

    # 2. Create two campaigns.
    campaign_1 = client.post(
        "/api/campaigns",
        json={
            "name": "Search Campaign",
            "channel": "search",
            "budget": 5000,
            "client_id": client_id
        }
    ).json()

    campaign_2 = client.post(
        "/api/campaigns",
        json={
            "name": "YouTube Campaign",
            "channel": "youtube",
            "budget": 3000,
            "client_id": client_id
        }
    ).json()

    # 3. Record a click with a user ID.
    client.post(
        "/api/events",
        json={
            "event_id": "click_1",
            "event_type": "click",
            "user_id": "user_123",
            "campaign_id": campaign_1["id"],
            "conversion_value": 0
        }
    )

    # 4. Record a click without a user ID.
    client.post(
        "/api/events",
        json={
            "event_id": "click_2",
            "event_type": "click",
            "user_id": None,
            "campaign_id": campaign_1["id"],
            "conversion_value": 0
        }
    )

    # 5. Record a conversion without a previous click.
    client.post(
        "/api/events",
        json={
            "event_id": "conversion_1",
            "event_type": "conversion",
            "user_id": "user_456",
            "campaign_id": campaign_1["id"],
            "conversion_value": 100
        }
    )

    # 6. Request diagnostics.
    response = client.get("/api/diagnostics")

    assert response.status_code == 200

    results = response.json()

    # 7. Verify the diagnostic summary.
    assert results["events_checked"] == 3
    assert results["campaigns_checked"] == 2
    assert results["total_issues"] == 3

    issue_types = [
        issue["issue_type"]
        for issue in results["issues"]
    ]

    # Missing user ID on click.
    assert "missing_user_id" in issue_types

    # Conversion without a previous click.
    assert "conversion_without_click" in issue_types

    # Campaign 2 has no recorded events.
    assert "campaign_without_activity" in issue_types
