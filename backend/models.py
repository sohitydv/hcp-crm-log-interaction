from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, JSON
from sqlalchemy.sql import func
from database import Base
import enum


class SentimentEnum(str, enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class Interaction(Base):
    """
    Core table: one row per logged HCP interaction.
    Populated either via the structured form or via the LangGraph
    'log_interaction' tool when the user talks to the chat assistant.
    """
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String(255), nullable=False, index=True)
    interaction_type = Column(String(50), default="Meeting")  # Meeting, Call, Email...
    interaction_date = Column(DateTime(timezone=True), server_default=func.now())
    attendees = Column(String(500), nullable=True)
    topics_discussed = Column(Text, nullable=True)

    # Stored as JSON arrays, e.g. ["Product X Brochure", "OncoBoost Phase III PDF"]
    materials_shared = Column(JSON, default=list)
    samples_distributed = Column(JSON, default=list)

    sentiment = Column(Enum(SentimentEnum), default=SentimentEnum.neutral)
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)

    # Free-text raw input the rep typed/spoke, kept for audit + LLM re-processing
    raw_input = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
