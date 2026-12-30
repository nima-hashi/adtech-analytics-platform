from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import engine, get_db, Base
from app import models, schemas
from app.analytics import calculate_campaign_metrics


# Create database tables if they don't exist.
Base.metadata.create_all(bind=engine)

# Initialize the FastAPI application.
app = FastAPI(
    title="AdTech Analytics Platform",
    description="Advertising campaign management and analytics API",
    version="1.0.0"
)


# ---------- GENERAL ENDPOINTS ----------

@app.get("/")
def root():
    return {
        "message": "AdTech Analytics API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# ---------- CLIENT ENDPOINTS ----------

@app.post(
    "/api/clients",
    response_model=schemas.ClientResponse,
    status_code=201
)
def create_client(
    client: schemas.ClientCreate,
    db: Session = Depends(get_db)
):
    new_client = models.Client(
        name=client.name,
        industry=client.industry
    )

    db.add(new_client)
    db.commit()
    db.refresh(new_client)

    return new_client


@app.get(
    "/api/clients",
    response_model=list[schemas.ClientResponse]
)
def get_clients(db: Session = Depends(get_db)):
    return db.query(models.Client).all()


# ---------- CAMPAIGN ENDPOINTS ----------

@app.post(
    "/api/campaigns",
    response_model=schemas.CampaignResponse,
    status_code=201
)
def create_campaign(
    campaign: schemas.CampaignCreate,
    db: Session = Depends(get_db)
):
    # Verify that the requested client exists.
    client = db.query(models.Client).filter(
        models.Client.id == campaign.client_id
    ).first()

    if not client:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )

    new_campaign = models.Campaign(
        name=campaign.name,
        channel=campaign.channel,
        budget=campaign.budget,
        client_id=campaign.client_id
    )

    db.add(new_campaign)
    db.commit()
    db.refresh(new_campaign)

    return new_campaign


@app.get(
    "/api/campaigns",
    response_model=list[schemas.CampaignResponse]
)
def get_campaigns(
    client_id: int | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Campaign)

    # Optionally filter campaigns by client.
    if client_id is not None:
        query = query.filter(
            models.Campaign.client_id == client_id
        )

    return query.all()


# ---------- AD EVENT ENDPOINTS ----------

@app.post(
    "/api/events",
    response_model=schemas.AdEventResponse,
    status_code=201
)
def create_event(
    event: schemas.AdEventCreate,
    db: Session = Depends(get_db)
):

    # 1. Check whether the campaign exists.
    campaign = db.query(models.Campaign).filter(
        models.Campaign.id == event.campaign_id
    ).first()

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    # 2. Check whether this event was already received.
    existing_event = db.query(models.AdEvent).filter(
        models.AdEvent.event_id == event.event_id
    ).first()

    if existing_event:
        raise HTTPException(
            status_code=409,
            detail="Duplicate event ID"
        )

    # 3. Create the event record.
    new_event = models.AdEvent(
        event_id=event.event_id,
        event_type=event.event_type,
        user_id=event.user_id,
        campaign_id=event.campaign_id,
        conversion_value=event.conversion_value
    )

    # 4. Save the event.
    try:
        db.add(new_event)
        db.commit()
        db.refresh(new_event)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Duplicate event ID"
        )

    return new_event


@app.get(
    "/api/events",
    response_model=list[schemas.AdEventResponse]
)
def get_events(
    campaign_id: int | None = None,
    db: Session = Depends(get_db)
):

    query = db.query(models.AdEvent)

    if campaign_id is not None:
        query = query.filter(
            models.AdEvent.campaign_id == campaign_id
        )

    return query.all()

# -------------------------
# Ad event endpoints
# -------------------------

@app.post(
    "/api/events",
    response_model=schemas.AdEventResponse,
    status_code=201
)
def create_event(event: schemas.AdEventCreate, db: Session = Depends(get_db)):

    # Check that the campaign exists.
    campaign = db.query(models.Campaign).filter(
        models.Campaign.id == event.campaign_id
    ).first()

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    # Check whether this event has already been received.
    existing_event = db.query(models.AdEvent).filter(
        models.AdEvent.event_id == event.event_id
    ).first()

    if existing_event:
        raise HTTPException(
            status_code=409,
            detail="Duplicate event ID"
        )

    # Create the new event.
    new_event = models.AdEvent(
        event_id=event.event_id,
        event_type=event.event_type,
        user_id=event.user_id,
        campaign_id=event.campaign_id,
        conversion_value=event.conversion_value
    )

    try:
        db.add(new_event)
        db.commit()
        db.refresh(new_event)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Duplicate event ID"
        )

    return new_event


@app.get(
    "/api/events",
    response_model=list[schemas.AdEventResponse]
)
def get_events(
    campaign_id: int | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.AdEvent)

    if campaign_id is not None:
        query = query.filter(
            models.AdEvent.campaign_id == campaign_id
        )

    return query.all()

@app.get("/api/campaigns/{campaign_id}/analytics")
def get_campaign_analytics(
    campaign_id: int,
    db: Session = Depends(get_db)
):
    # 1. Check whether the campaign exists.
    campaign = db.query(models.Campaign).filter(
        models.Campaign.id == campaign_id
    ).first()

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    # 2. Retrieve all events belonging to this campaign.
    events = db.query(models.AdEvent).filter(
        models.AdEvent.campaign_id == campaign_id
    ).all()

    # 3. Calculate performance metrics.
    metrics = calculate_campaign_metrics(events)

    # 4. Return campaign details and analytics.
    return {
        "campaign_id": campaign.id,
        "campaign_name": campaign.name,
        "channel": campaign.channel,
        "metrics": metrics
    }

