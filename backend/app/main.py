
# FastAPI tools for creating the API, handling dependencies,
# and returning HTTP errors.
from fastapi import FastAPI, Depends, HTTPException

# SQLAlchemy database session.
from sqlalchemy.orm import Session

# Handles database uniqueness or integrity errors.
from sqlalchemy.exc import IntegrityError

# Database connection, session dependency, and ORM base.
from app.database import engine, get_db, Base

# Database models and Pydantic request/response schemas.
from app import models, schemas

# Business logic for campaign analytics and attribution.
from app.analytics import calculate_campaign_metrics
from app.attribution import calculate_last_click_attribution

from app.diagnostics import run_data_quality_checks

from fastapi.middleware.cors import CORSMiddleware


# Create all database tables if they do not already exist.
Base.metadata.create_all(bind=engine)

# Initialize the FastAPI application.
app = FastAPI(
    title="AdTech Analytics Platform",
    description="API for advertising events, campaign analytics, and conversion attribution.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/")
def root():
    """Basic endpoint to confirm that the API is running."""
    return {"message": "AdTech Analytics Platform API"}


@app.get("/health")
def health_check():
    """Health check endpoint for monitoring the API."""
    return {"status": "healthy"}


# --------------------------------------------------
# CLIENT ENDPOINTS
# --------------------------------------------------

@app.post("/api/clients", response_model=schemas.ClientResponse, status_code=201)
def create_client(client: schemas.ClientCreate, db: Session = Depends(get_db)):
    """Create a new advertising client."""

    # Convert the validated request data into a database model.
    db_client = models.Client(
        name=client.name,
        industry=client.industry
    )

    # Save the client to the database.
    db.add(db_client)
    db.commit()

    # Refresh to retrieve database-generated fields such as ID.
    db.refresh(db_client)

    return db_client


@app.get("/api/clients", response_model=list[schemas.ClientResponse])
def get_clients(db: Session = Depends(get_db)):
    """Retrieve all clients."""
    return db.query(models.Client).all()


# --------------------------------------------------
# CAMPAIGN ENDPOINTS
# --------------------------------------------------

@app.post("/api/campaigns", response_model=schemas.CampaignResponse, status_code=201)
def create_campaign(campaign: schemas.CampaignCreate, db: Session = Depends(get_db)):
    """Create an advertising campaign for an existing client."""

    # Confirm that the requested client exists.
    client = (
        db.query(models.Client)
        .filter(models.Client.id == campaign.client_id)
        .first()
    )

    if not client:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )

    # Create the campaign using validated request data.
    db_campaign = models.Campaign(
        name=campaign.name,
        channel=campaign.channel,
        budget=campaign.budget,
        client_id=campaign.client_id
    )

    db.add(db_campaign)
    db.commit()
    db.refresh(db_campaign)

    return db_campaign


@app.get("/api/campaigns", response_model=list[schemas.CampaignResponse])
def get_campaigns(
    client_id: int | None = None,
    db: Session = Depends(get_db)
):
    """Retrieve campaigns, optionally filtered by client."""

    query = db.query(models.Campaign)

    # Apply the client filter only when one is provided.
    if client_id is not None:
        query = query.filter(models.Campaign.client_id == client_id)

    return query.all()


# --------------------------------------------------
# AD EVENT ENDPOINTS
# --------------------------------------------------

@app.post("/api/events", response_model=schemas.AdEventResponse, status_code=201)
def create_event(event: schemas.AdEventCreate, db: Session = Depends(get_db)):
    """Ingest an impression, click, or conversion event."""

    # Make sure the event belongs to an existing campaign.
    campaign = (
        db.query(models.Campaign)
        .filter(models.Campaign.id == event.campaign_id)
        .first()
    )

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    # Prevent the same event from being ingested more than once.
    existing_event = (
        db.query(models.AdEvent)
        .filter(models.AdEvent.event_id == event.event_id)
        .first()
    )

    if existing_event:
        raise HTTPException(
            status_code=409,
            detail="Event already exists"
        )

    # Create the event using the validated request data.
    db_event = models.AdEvent(
        event_id=event.event_id,
        event_type=event.event_type,
        user_id=event.user_id,
        campaign_id=event.campaign_id,
        conversion_value=event.conversion_value
    )

    try:
        db.add(db_event)
        db.commit()
        db.refresh(db_event)

    except IntegrityError:
        # Roll back the transaction if a database constraint fails.
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Could not create event. Check for duplicate event IDs."
        )

    return db_event


@app.get("/api/events", response_model=list[schemas.AdEventResponse])
def get_events(
    campaign_id: int | None = None,
    db: Session = Depends(get_db)
):
    """Retrieve all events, optionally filtered by campaign."""

    query = db.query(models.AdEvent)

    if campaign_id is not None:
        query = query.filter(models.AdEvent.campaign_id == campaign_id)

    return query.all()


# --------------------------------------------------
# CAMPAIGN ANALYTICS ENDPOINT
# --------------------------------------------------

@app.get("/api/campaigns/{campaign_id}/analytics")
def get_campaign_analytics(campaign_id: int, db: Session = Depends(get_db)):
    """Calculate performance metrics for a specific campaign."""

    # Find the requested campaign.
    campaign = (
        db.query(models.Campaign)
        .filter(models.Campaign.id == campaign_id)
        .first()
    )

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    # Retrieve all events associated with this campaign.
    events = (
        db.query(models.AdEvent)
        .filter(models.AdEvent.campaign_id == campaign_id)
        .all()
    )

    # Calculate impressions, clicks, conversions, CTR, etc.
    metrics = calculate_campaign_metrics(events)

    return {
        "campaign_id": campaign.id,
        "campaign_name": campaign.name,
        "channel": campaign.channel,
        "metrics": metrics
    }


# --------------------------------------------------
# CONVERSION ATTRIBUTION ENDPOINT
# --------------------------------------------------

@app.get("/api/attribution")
def get_attribution(db: Session = Depends(get_db)):
    """
    Calculate last-click attribution across all campaigns.

    The most recent earlier click from the same user
    receives credit for that user's conversion.
    """

    # Load events from ALL campaigns.
    # This is important because a user might click one campaign
    # and later convert through a different campaign.
    events = (
        db.query(models.AdEvent)
        .order_by(
            models.AdEvent.created_at,
            models.AdEvent.id
        )
        .all()
    )

    # Apply the last-click attribution model.
    results = calculate_last_click_attribution(events)

    # Count conversions that received campaign attribution.
    attributed_count = sum(
        1 for result in results
        if result["attributed_campaign_id"] is not None
    )

    return {
        "attribution_model": "last_click",
        "total_conversions": len(results),
        "attributed_conversions": attributed_count,
        "conversions": results
    }


# --------------------------------------------------
# DATA QUALITY DIAGNOSTICS ENDPOINT
# --------------------------------------------------

@app.get("/api/diagnostics")
def get_data_quality_diagnostics(db: Session = Depends(get_db)):
    """
    Analyze advertising events and campaigns
    to identify potential data quality problems.
    """

    # Retrieve all advertising events.
    events = (
        db.query(models.AdEvent)
        .order_by(
            models.AdEvent.created_at,
            models.AdEvent.id
        )
        .all()
    )

    # Retrieve all campaigns.
    campaigns = db.query(models.Campaign).all()

    # Run the diagnostic checks.
    results = run_data_quality_checks(events, campaigns)

    return results

