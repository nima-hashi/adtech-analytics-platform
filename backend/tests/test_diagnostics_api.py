
def test_data_quality_diagnostics(client):
    """
    Verify that the diagnostics endpoint identifies missing user IDs,
    conversions without clicks, and campaigns without activity.
    """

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

    # 2. Create two campaigns.
    campaign_1_response = client.post(
        "/api/campaigns",
        json={
            "name": "Search Campaign",
            "channel": "search",
            "budget": 5000,
            "client_id": client_id
        }
    )

    assert campaign_1_response.status_code == 201
    campaign_1 = campaign_1_response.json()

    campaign_2_response = client.post(
        "/api/campaigns",
        json={
            "name": "YouTube Campaign",
            "channel": "youtube",
            "budget": 3000,
            "client_id": client_id
        }
    )

    assert campaign_2_response.status_code == 201
    campaign_2 = campaign_2_response.json()

    # 3. Record a click with a user ID.
    click_1 = client.post(
        "/api/events",
        json={
            "event_id": "click_1",
            "event_type": "click",
            "user_id": "user_123",
            "campaign_id": campaign_1["id"],
            "conversion_value": 0
        }
    )

    assert click_1.status_code == 201

    # 4. Record a click without a user ID.
    click_2 = client.post(
        "/api/events",
        json={
            "event_id": "click_2",
            "event_type": "click",
            "user_id": None,
            "campaign_id": campaign_1["id"],
            "conversion_value": 0
        }
    )

    assert click_2.status_code == 201

    # 5. Record a conversion without a previous click.
    conversion = client.post(
        "/api/events",
        json={
            "event_id": "conversion_1",
            "event_type": "conversion",
            "user_id": "user_456",
            "campaign_id": campaign_1["id"],
            "conversion_value": 100
        }
    )

    assert conversion.status_code == 201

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

    # Verify each expected diagnostic.
    assert "missing_user_id" in issue_types
    assert "conversion_without_click" in issue_types
    assert "campaign_without_activity" in issue_types
