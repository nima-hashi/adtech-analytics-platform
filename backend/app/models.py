
from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Integer,
    Float,
    ForeignKey,
    DateTime,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# Represents an agency's customer.
class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    industry: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    # One client can have multiple advertising campaigns.
    campaigns: Mapped[list["Campaign"]] = relationship(
        back_populates="client",
        cascade="all, delete-orphan"
    )


# Represents an advertising campaign.
class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    channel: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    budget: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
        nullable=False
    )

    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    # Many campaigns can belong to one client.
    client: Mapped["Client"] = relationship(
        back_populates="campaigns"
    )

    # One campaign can generate many advertising events.
    events: Mapped[list["AdEvent"]] = relationship(
        back_populates="campaign",
        cascade="all, delete-orphan"
    )


# Represents an interaction with an advertisement.
class AdEvent(Base):
    __tablename__ = "ad_events"

    __table_args__ = (
        CheckConstraint(
            "event_type IN ('impression', 'click', 'conversion')",
            name="valid_event_type"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    event_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    # Unique identifier for deduplication.
    event_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    # Optional anonymous identifier for customer journeys.
    user_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    # Monetary value associated with a conversion.
    conversion_value: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False
    )

    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    campaign: Mapped["Campaign"] = relationship(
        back_populates="events"
    )
