from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Record(Base):
    """Columns shared by every table."""

    __abstract__ = True
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class User(Record):
    __tablename__ = "users"
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))


class Conversation(Record):
    __tablename__ = "conversations"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(200))


class PromptRequest(Record):
    __tablename__ = "prompt_requests"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    conversation_id: Mapped[int | None] = mapped_column(ForeignKey("conversations.id"))
    prompt_text: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(20), default="direct")


class DetectionResult(Record):
    __tablename__ = "detection_results"
    request_id: Mapped[int] = mapped_column(ForeignKey("prompt_requests.id"), unique=True)
    model_name: Mapped[str] = mapped_column(String(100))
    label: Mapped[str] = mapped_column(String(30))
    confidence: Mapped[float]
    processing_ms: Mapped[float]


class RiskAssessment(Record):
    __tablename__ = "risk_assessments"
    request_id: Mapped[int] = mapped_column(ForeignKey("prompt_requests.id"), unique=True)
    score: Mapped[float]
    level: Mapped[str] = mapped_column(String(10))


class PolicyDecisionRecord(Record):
    __tablename__ = "policy_decisions"
    request_id: Mapped[int] = mapped_column(ForeignKey("prompt_requests.id"), unique=True)
    action: Mapped[str] = mapped_column(String(10))
    human_approved: Mapped[bool] = mapped_column(default=False)
    executed: Mapped[bool] = mapped_column(default=False)


class LLMResponse(Record):
    __tablename__ = "llm_responses"
    request_id: Mapped[int] = mapped_column(ForeignKey("prompt_requests.id"), unique=True)
    model_name: Mapped[str] = mapped_column(String(100))
    response_text: Mapped[str | None] = mapped_column(Text)
    error: Mapped[str | None] = mapped_column(Text)
    response_ms: Mapped[float | None]


class AuditLog(Record):
    __tablename__ = "audit_logs"
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(50))
    details: Mapped[dict | None] = mapped_column(JSON)