import uuid
from sqlalchemy import Column, String, Text, Integer, Boolean, DateTime, ForeignKey, UniqueConstraint, Index, Float, ForeignKeyConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector

from app.db.database import Base
from app.config import EMBEDDING_DIM


class Patient(Base):
    __tablename__ = "patients"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    mrn = Column(String(128), unique=True, nullable=True)
    demographics = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Visit(Base):
    __tablename__ = "visits"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="SET NULL"), nullable=True)
    occurred_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    visit_type = Column(String(64), nullable=True)

    __table_args__ = (UniqueConstraint("patient_id", "occurred_at", name="uq_visit_patient_time"),)


class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="SET NULL"), nullable=True)
    visit_id = Column(UUID(as_uuid=True), ForeignKey("visits.id", ondelete="SET NULL"), nullable=True)
    file_hash = Column(String(64), nullable=False, unique=True)
    file_name = Column(Text, nullable=False)
    mime_type = Column(String(128), nullable=True)
    size_bytes = Column(Integer, nullable=True)
    contains_table = Column(Boolean, nullable=True)
    engine_used = Column(String(32), nullable=True)
    processing_time_ms = Column(Integer, nullable=True)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_documents_patient_uploaded", "patient_id", "uploaded_at"),
    )


class OcrCache(Base):
    __tablename__ = "ocr_cache"

    file_hash = Column(String(64), primary_key=True)
    extracted_text = Column(Text, nullable=False)
    engine_used = Column(String(32), nullable=True)
    confidence = Column(Float, nullable=True)
    contains_table = Column(Boolean, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        ForeignKeyConstraint(["file_hash"], ["documents.file_hash"], name="fk_ocr_document_filehash", ondelete="CASCADE"),
    )


class Summary(Base):
    __tablename__ = "summaries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="SET NULL"), nullable=True)
    visit_id = Column(UUID(as_uuid=True), ForeignKey("visits.id", ondelete="SET NULL"), nullable=True)
    state_hash = Column(String(64), nullable=False)
    model_name = Column(String(64), nullable=True)
    summary_text = Column(Text, nullable=False)
    structured_summary = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint("patient_id", "state_hash", name="uq_summary_patient_state"),
        Index("idx_summary_patient_created", "patient_id", "created_at"),
        Index("idx_summary_state_hash", "state_hash"),
    )


class SummaryEmbedding(Base):
    __tablename__ = "summary_embeddings"

    summary_id = Column(UUID(as_uuid=True), ForeignKey("summaries.id", ondelete="CASCADE"), primary_key=True)
    embedding = Column(Vector(EMBEDDING_DIM), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_summary_embeddings_hnsw", "embedding", postgresql_using="hnsw"),
    )
