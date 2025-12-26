"""
Training models for learning paths, labs, and CTF challenges
"""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, String, Text, DateTime, Enum, Integer, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship

from app.db.session import Base


class DifficultyLevel(str, PyEnum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class ProgressStatus(str, PyEnum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TrainingPath(Base):
    __tablename__ = "training_paths"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=False)

    # Details
    difficulty = Column(Enum(DifficultyLevel), default=DifficultyLevel.BEGINNER)
    estimated_hours = Column(Integer, nullable=True)
    prerequisites = Column(JSON, nullable=True)

    # Content
    modules = Column(JSON, nullable=False)  # List of module objects
    skills = Column(JSON, nullable=True)  # Skills covered

    # Metadata
    icon = Column(String(50), nullable=True)
    color = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<TrainingPath {self.name}>"


class TrainingProgress(Base):
    __tablename__ = "training_progress"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    path_id = Column(String(36), ForeignKey("training_paths.id"), nullable=False)
    module_id = Column(String(100), nullable=False)

    # Progress
    status = Column(Enum(ProgressStatus), default=ProgressStatus.NOT_STARTED)
    score = Column(Integer, nullable=True)
    time_spent_seconds = Column(Integer, default=0)
    attempts = Column(Integer, default=0)

    # Completion details
    completed_exercises = Column(JSON, nullable=True)

    # Timestamps
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    last_activity = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="training_progress")

    def __repr__(self):
        return f"<TrainingProgress {self.user_id} - {self.path_id}>"


class CTFChallenge(Base):
    __tablename__ = "ctf_challenges"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(100), nullable=False)

    # Challenge details
    difficulty = Column(Enum(DifficultyLevel), default=DifficultyLevel.BEGINNER)
    points = Column(Integer, nullable=False)
    flag = Column(String(255), nullable=False)  # Hashed flag
    flag_format = Column(String(100), nullable=True)  # e.g., "FLAG{...}"

    # Content
    instructions = Column(Text, nullable=True)
    hints = Column(JSON, nullable=True)  # List of hints with point deductions
    resources = Column(JSON, nullable=True)  # Attachments, URLs, etc.
    environment = Column(JSON, nullable=True)  # Lab environment config

    # Statistics
    solve_count = Column(Integer, default=0)
    attempt_count = Column(Integer, default=0)

    # Metadata
    author = Column(String(100), nullable=True)
    tags = Column(JSON, nullable=True)
    is_active = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<CTFChallenge {self.name}>"


class CTFSubmission(Base):
    __tablename__ = "ctf_submissions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    challenge_id = Column(String(36), ForeignKey("ctf_challenges.id"), nullable=False)

    # Submission
    submitted_flag = Column(String(255), nullable=False)
    is_correct = Column(Boolean, nullable=False)
    points_earned = Column(Integer, default=0)
    hints_used = Column(Integer, default=0)

    # Metadata
    ip_address = Column(String(45), nullable=True)

    # Timestamp
    submitted_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<CTFSubmission {self.user_id} - {self.challenge_id}>"
