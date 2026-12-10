from datetime import datetime, timezone
from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from app.database.session import Base


def _now():
    return datetime.now(timezone.utc)


class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, default=list)
    preferred_skills = Column(JSON, default=list)
    required_experience = Column(Float, default=0.0)
    required_education = Column(String(50), default="")
    created_at = Column(DateTime, default=_now)
    candidates = relationship("Candidate", back_populates="job", cascade="all, delete-orphan")


class Candidate(Base):
    __tablename__ = "candidates"
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False)
    name = Column(String(200), default="Unknown")
    email = Column(String(200), default="")
    phone = Column(String(50), default="")
    resume_filename = Column(String(300), nullable=False)
    file_hash = Column(String(64), index=True)
    extracted_text = Column(Text, default="")
    skills = Column(JSON, default=list)
    education = Column(JSON, default=list)
    experience = Column(JSON, default=dict)
    certifications = Column(JSON, default=list)
    projects = Column(JSON, default=list)
    matching_score = Column(Float, default=0.0)
    score_breakdown = Column(JSON, default=dict)
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=dict)
    explanation = Column(Text, default="")
    status = Column(String(30), default="processed")
    error = Column(Text, default="")
    created_at = Column(DateTime, default=_now)
    job = relationship("Job", back_populates="candidates")
