"""SQLAlchemy ORM models for MedMind."""

import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from db.connection import Base


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)
    clerk_id = Column(String(255), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False)
    language_preference = Column(String(10), nullable=False, server_default="en")
    consent_given = Column(Boolean, nullable=False, server_default="false")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
class Report(Base):
    __tablename__ = "reports"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    file_name = Column(String(500), nullable=False)
    storage_path = Column(Text, nullable=False)
    status = Column(String(50), nullable=False, server_default="pending")
    raw_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    processed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", back_populates="reports")
    analyses = relationship("ReportAnalysis", back_populates="report", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="report")


# ---------------------------------------------------------------------------
# ReportAnalysis
# ---------------------------------------------------------------------------
class ReportAnalysis(Base):
    __tablename__ = "report_analyses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)
    report_id = Column(
        UUID(as_uuid=True),
        ForeignKey("reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    language = Column(String(10), nullable=False, server_default="en")
    simplified_explanation = Column(Text, nullable=False)
    risk_level = Column(String(20), nullable=False)
    doctor_prep_notes = Column(Text, nullable=False)
    when_to_see_doctor = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    report = relationship("Report", back_populates="analyses")
    blood_values = relationship("BloodValue", back_populates="analysis", cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# BloodValue
# ---------------------------------------------------------------------------
class BloodValue(Base):
    __tablename__ = "blood_values"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)
    analysis_id = Column(
        UUID(as_uuid=True),
        ForeignKey("report_analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    parameter_name = Column(String(255), nullable=False)
    value = Column(Numeric, nullable=False)
    unit = Column(String(50), nullable=False)
    normal_range_low = Column(Numeric, nullable=True)
    normal_range_high = Column(Numeric, nullable=True)
    status = Column(String(20), nullable=False)
    explanation = Column(Text, nullable=True)

    # Relationships
    analysis = relationship("ReportAnalysis", back_populates="blood_values")


# ---------------------------------------------------------------------------
# Conversation
# ---------------------------------------------------------------------------
class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    report_id = Column(
        UUID(as_uuid=True),
        ForeignKey("reports.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="conversations")
    report = relationship("Report", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# Message
# ---------------------------------------------------------------------------
class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)
    conversation_id = Column(
        UUID(as_uuid=True),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    language = Column(String(10), nullable=False, server_default="en")
    safety_flagged = Column(Boolean, nullable=False, server_default="false")
    safety_flag_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")
    citations = relationship("Citation", back_populates="message", cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# Citation
# ---------------------------------------------------------------------------
class Citation(Base):
    __tablename__ = "citations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)
    message_id = Column(
        UUID(as_uuid=True),
        ForeignKey("messages.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_name = Column(String(255), nullable=False)
    source_url = Column(Text, nullable=True)
    chunk_text = Column(Text, nullable=True)
    relevance_score = Column(Numeric(4, 3), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Relationships
    message = relationship("Message", back_populates="citations")
