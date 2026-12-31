
"""
Tests for campaign listing, filtering, and status management.
"""


def create_test_campaign(client, name, channel, budget=5000):
    """
    Helper function that creates a client and campaign.

    Returns the campaign data from the API.
    """

    client_response = client.post(
        "/api/clients",
        json={
            "name": "Test Agency",
            "industry": "E-commerce"
        }
    )

    assert client_response.status_code == 201
    client_id = client_response.json()["id"]

    campaign_response = client.post(
        "/api/campaigns",
        json={
            "name": name,
            "channel": channel,
            "budget": budget,
            "client_id": client_id
        }
    )

    assert campaign_response.status_code == 201

    return campaign_response.json()


def test_get_all_campaigns(client):
    """Verify that the API returns all campaigns."""

    create_test_campaign(client, "Search Campaign", "search")
    create_test_campaign(client, "YouTube Campaign", "youtube")

    response = client.get("/api/campaigns")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_filter_campaigns_by_channel(client):
    """Verify that campaigns can be filtered by advertising channel."""

    create_test_campaign(client, "Search Campaign", "search")
    create_test_campaign(client, "YouTube Campaign", "youtube")

    response = client.get("/api/campaigns?channel=search")

    assert response.status_code == 200

    campaigns = response.json()

    assert len(campaigns) == 1
    assert campaigns[0]["channel"] == "search"


def test_filter_campaigns_by_status(client):
    """Verify that campaigns can be filtered by active or paused status."""

    active_campaign = create_test_campaign(
        client, "Active Campaign", "search"
    )
    paused_campaign = create_test_campaign(
        client, "Paused Campaign", "youtube"
    )

    client.put(
        f"/api/campaigns/{paused_campaign['id']}/status",
        json={"status": "paused"}
    )

    response = client.get("/api/campaigns?status=active")

    assert response.status_code == 200

    campaigns = response.json()

    assert len(campaigns) == 1
    assert campaigns[0]["id"] == active_campaign["id"]
    assert campaigns[0]["status"] == "active"


def test_filter_campaigns_by_client_and_channel(client):
    """Verify that multiple campaign filters can be combined."""

    first_campaign = create_test_campaign(
        client, "Search Campaign", "search"
    )
    create_test_campaign(client, "YouTube Campaign", "youtube")

    response = client.get(
        f"/api/campaigns?client_id={first_campaign['client_id']}&channel=search"
    )

    assert response.status_code == 200

    campaigns = response.json()

    assert len(campaigns) == 1
    assert campaigns[0]["id"] == first_campaign["id"]


def test_invalid_campaign_channel_filter(client):
    """Verify that an unsupported channel returns HTTP 400."""

    response = client.get("/api/campaigns?channel=social_media")

    assert response.status_code == 400


def test_invalid_campaign_status_filter(client):
    """Verify that an unsupported status filter returns HTTP 400."""

    response = client.get("/api/campaigns?status=deleted")

    assert response.status_code == 400


def test_pause_campaign(client):
    """Verify that an active campaign can be paused."""

    campaign = create_test_campaign(
        client, "Search Campaign", "search"
    )

    response = client.put(
        f"/api/campaigns/{campaign['id']}/status",
        json={"status": "paused"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "paused"


def test_resume_campaign(client):
    """Verify that a paused campaign can be made active again."""

    campaign = create_test_campaign(
        client, "Search Campaign", "search"
    )

    # Pause the campaign first.
    pause_response = client.put(
        f"/api/campaigns/{campaign['id']}/status",
        json={"status": "paused"}
    )

    assert pause_response.status_code == 200

    # Resume the campaign.
    resume_response = client.put(
        f"/api/campaigns/{campaign['id']}/status",
        json={"status": "active"}
    )

    assert resume_response.status_code == 200
    assert resume_response.json()["status"] == "active"


def test_invalid_campaign_status_request(client):
    """Verify that an unsupported status in the request body is rejected."""

    campaign = create_test_campaign(
        client, "Search Campaign", "search"
    )

    response = client.put(
        f"/api/campaigns/{campaign['id']}/status",
        json={"status": "deleted"}
    )

    assert response.status_code == 422


def test_update_missing_campaign(client):
    """Verify that updating a nonexistent campaign returns HTTP 404."""

    response = client.put(
        "/api/campaigns/9999/status",
        json={"status": "paused"}
    )

    assert response.status_code == 404


def test_campaign_status_persists(client):
    """Verify that a status change is reflected in subsequent API requests."""

    campaign = create_test_campaign(
        client, "Search Campaign", "search"
    )

    client.put(
        f"/api/campaigns/{campaign['id']}/status",
        json={"status": "paused"}
    )

    response = client.get("/api/campaigns")

    assert response.status_code == 200

    campaigns = response.json()

    updated_campaign = next(
        item for item in campaigns
        if item["id"] == campaign["id"]
    )

    assert updated_campaign["status"] == "paused"
