
def calculate_last_click_attribution(events):
    """
    Attribute each conversion to the most recent
    earlier click from the same user.
    """

    # Store the most recent click for each user.
    last_click_by_user = {}

    # Store attribution results.
    attribution_results = []

    # Process events in chronological order.
    sorted_events = sorted(
        events,
        key=lambda event: (event.created_at, event.id)
    )

    for event in sorted_events:

        # Remember clicks made by users.
        if event.event_type == "click" and event.user_id is not None:
            last_click_by_user[event.user_id] = event

        # Attribute conversions to the latest earlier click.
        elif event.event_type == "conversion" and event.user_id is not None:

            last_click = last_click_by_user.get(event.user_id)

            if last_click:
                attribution_results.append({
                    "conversion_event_id": event.event_id,
                    "user_id": event.user_id,
                    "conversion_value": event.conversion_value,
                    "attributed_campaign_id": last_click.campaign_id,
                    "attributed_click_event_id": last_click.event_id,
                    "conversion_campaign_id": event.campaign_id,
                })
            else:
                attribution_results.append({
                    "conversion_event_id": event.event_id,
                    "user_id": event.user_id,
                    "conversion_value": event.conversion_value,
                    "attributed_campaign_id": None,
                    "attributed_click_event_id": None,
                    "conversion_campaign_id": event.campaign_id,
                })

    return attribution_results
