
def run_data_quality_checks(events, campaigns):
    """
    Inspect advertising events and campaigns for data quality issues.

    Checks:
    1. Clicks missing user IDs.
    2. Conversions missing user IDs.
    3. Conversions without a previous click.
    4. Campaigns with no recorded events.
    """

    issues = []

    # Track the most recent click for each identifiable user.
    last_click_by_user = {}

    # Track which campaigns have received events.
    active_campaign_ids = set()

    # Process events chronologically.
    sorted_events = sorted(
        events,
        key=lambda event: (event.created_at, event.id)
    )

    for event in sorted_events:

        # Record that this campaign has activity.
        active_campaign_ids.add(event.campaign_id)

        # Check whether clicks have an associated user ID.
        if event.event_type == "click":

            if event.user_id is None:
                issues.append({
                    "issue_type": "missing_user_id",
                    "severity": "warning",
                    "message": "Click event is missing a user ID.",
                    "event_id": event.event_id,
                    "campaign_id": event.campaign_id
                })

            else:
                # Remember this user's most recent click.
                last_click_by_user[event.user_id] = event

        # Check conversion events.
        elif event.event_type == "conversion":

            if event.user_id is None:
                issues.append({
                    "issue_type": "missing_user_id",
                    "severity": "warning",
                    "message": "Conversion event is missing a user ID.",
                    "event_id": event.event_id,
                    "campaign_id": event.campaign_id
                })

            elif event.user_id not in last_click_by_user:
                issues.append({
                    "issue_type": "conversion_without_click",
                    "severity": "warning",
                    "message": "Conversion has no earlier click from the same user.",
                    "event_id": event.event_id,
                    "campaign_id": event.campaign_id
                })

    # Identify campaigns that have not received any events.
    for campaign in campaigns:

        if campaign.id not in active_campaign_ids:
            issues.append({
                "issue_type": "campaign_without_activity",
                "severity": "info",
                "message": "Campaign has no recorded advertising events.",
                "event_id": None,
                "campaign_id": campaign.id
            })

    # Return a summary and the individual issues.
    return {
        "events_checked": len(events),
        "campaigns_checked": len(campaigns),
        "total_issues": len(issues),
        "issues": issues
    }
