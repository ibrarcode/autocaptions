from sqlalchemy import Column, String, DateTime, Boolean, BigInteger, Integer, Float, Text, ForeignKey, Table, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from uuid import uuid4
from app.db.base import Base


class User(Base):
    """User model"""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    first_name = Column(String(255))
    last_name = Column(String(255))
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    projects = relationship("Project", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_user_email_active", "email", "is_active"),
    )


class Project(Base):
    """Project model"""
    __tablename__ = "projects"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="projects")
    media_files = relationship("MediaFile", back_populates="project", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_project_user_id_created", "user_id", "created_at"),
    )


class MediaFile(Base):
    """Media file model"""
    __tablename__ = "media_files"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    filename = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)
    mime_type = Column(String(100), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    duration = Column(Float)
    width = Column(Integer)
    height = Column(Integer)
    format = Column(String(10), default="mp4")
    upload_path = Column(String(500), nullable=False)
    thumbnail_path = Column(String(500))
    status = Column(String(20), default="PENDING", index=True)  # PENDING, PROCESSING, COMPLETED, FAILED
    error_message = Column(Text)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="media_files")
    transcriptions = relationship("Transcription", back_populates="media_file", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_media_user_project_status", "user_id", "project_id", "status"),
    )


class Transcription(Base):
    """Transcription model"""
    __tablename__ = "transcriptions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    media_file_id = Column(String(36), ForeignKey("media_files.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    provider = Column(String(50), default="WHISPER", nullable=False)
    status = Column(String(20), default="PENDING", index=True)  # PENDING, PROCESSING, COMPLETED, FAILED
    raw_text = Column(Text)
    confidence = Column(Float)
    processing_time = Column(Integer)  # in milliseconds
    error_message = Column(Text)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    media_file = relationship("MediaFile", back_populates="transcriptions")
    segments = relationship("Segment", back_populates="transcription", cascade="all, delete-orphan")
    captions = relationship("Caption", back_populates="transcription", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_transcription_media_user_status", "media_file_id", "user_id", "status"),
    )


class Segment(Base):
    """Caption segment/subtitle model"""
    __tablename__ = "segments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    transcription_id = Column(String(36), ForeignKey("transcriptions.id", ondelete="CASCADE"), nullable=False, index=True)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    text = Column(Text, nullable=False)
    confidence = Column(Float)
    speaker = Column(String(255))
    order = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    # Relationships
    transcription = relationship("Transcription", back_populates="segments")

    __table_args__ = (
        Index("idx_segment_transcription_order", "transcription_id", "order"),
        Index("idx_segment_time_range", "transcription_id", "start_time", "end_time"),
    )


class Caption(Base):
    """Caption/styled subtitle model"""
    __tablename__ = "captions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    transcription_id = Column(String(36), ForeignKey("transcriptions.id", ondelete="CASCADE"), nullable=False, index=True)
    template_id = Column(String(36), ForeignKey("templates.id", ondelete="RESTRICT"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    format = Column(String(10), default="SRT")  # SRT, VTT, JSON
    export_path = Column(String(500))
    status = Column(String(20), default="GENERATED", index=True)  # GENERATED, EXPORTED, ARCHIVED
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    transcription = relationship("Transcription", back_populates="captions")
    template = relationship("Template", back_populates="captions")

    __table_args__ = (
        Index("idx_caption_transcription_template", "transcription_id", "template_id"),
    )


class Template(Base):
    """Caption template model"""
    __tablename__ = "templates"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name = Column(String(255), unique=True, nullable=False)
    description = Column(Text)
    pattern = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True, index=True)
    is_default = Column(Boolean, default=False)
    icon = Column(String(50))
    tags = Column(String(500))  # Comma-separated tags
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    captions = relationship("Caption", back_populates="template", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_template_active", "is_active"),
        Index("idx_template_default", "is_default"),
    )
