
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, engine, get_db, SessionLocal


# Create a test client for making API requests.
client = TestClient(app)


# Reset the database before each test.
def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_cross_campaign_last_click_attribution():

    # 1. Create a client.
    client_response = client.post(
        "/api/clients",
        json={
            "name": "Test Agency",
            "industry": "E-commerce"
        }
    )

    assert client_response.status_code == 201
    client_id = client_response.json()["id"]

    # 2. Create the first campaign (Search).
    search_response = client.post(
        "/api/campaigns",
        json={
            "name": "Search Campaign",
            "channel": "search",
            "budget": 5000,
            "client_id": client_id
        }
    )

    assert search_response.status_code == 201
    search_campaign_id = search_response.json()["id"]

    # 3. Create the second campaign (YouTube).
    youtube_response = client.post(
        "/api/campaigns",
        json={
            "name": "YouTube Campaign",
            "channel": "youtube",
            "budget": 3000,
            "client_id": client_id
        }
    )

    assert youtube_response.status_code == 201
    youtube_campaign_id = youtube_response.json()["id"]

    # 4. User clicks the Search campaign first.
    first_click = client.post(
        "/api/events",
        json={
            "event_id": "click_search",
            "event_type": "click",
            "user_id": "user_123",
            "campaign_id": search_campaign_id,
            "conversion_value": 0
        }
    )

    assert first_click.status_code == 201

    # 5. The same user later clicks the YouTube campaign.
    second_click = client.post(
        "/api/events",
        json={
            "event_id": "click_youtube",
            "event_type": "click",
            "user_id": "user_123",
            "campaign_id": youtube_campaign_id,
            "conversion_value": 0
        }
    )

    assert second_click.status_code == 201

    # 6. The user makes a $100 conversion.
    conversion = client.post(
        "/api/events",
        json={
            "event_id": "conversion_100",
            "event_type": "conversion",
            "user_id": "user_123",
            "campaign_id": search_campaign_id,
            "conversion_value": 100
        }
    )

    assert conversion.status_code == 201

    # 7. Request attribution across all campaigns.
    attribution_response = client.get("/api/attribution")

    assert attribution_response.status_code == 200

    result = attribution_response.json()

    # 8. Verify the latest click receives attribution.
    assert result["attribution_model"] == "last_click"
    assert result["total_conversions"] == 1
    assert result["attributed_conversions"] == 1

    attributed_conversion = result["conversions"][0]

    assert attributed_conversion["conversion_event_id"] == "conversion_100"
    assert attributed_conversion["conversion_campaign_id"] == search_campaign_id
    assert attributed_conversion["conversion_value"] == 100
    assert attributed_conversion["attributed_campaign_id"] == youtube_campaign_id
    assert attributed_conversion["attributed_click_event_id"] == "click_youtube"
