"""
HealthIntelligence AI - Database Models
"""

from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Boolean, 
    Text, ForeignKey, Enum, JSON, ARRAY, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    """User roles"""
    ADMIN = "admin"
    PHYSICIAN = "physician"
    NURSE = "nurse"
    PATIENT = "patient"
    RESEARCHER = "researcher"


class RiskLevel(str, enum.Enum):
    """Risk levels for predictions"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertStatus(str, enum.Enum):
    """Alert statuses"""
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.PATIENT)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    phone = Column(String(20), nullable=True)
    department = Column(String(100), nullable=True)
    license_number = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    patients = relationship("Patient", back_populates="provider")
    alerts = relationship("Alert", back_populates="user")
    chat_messages = relationship("ChatMessage", back_populates="user")


class Patient(Base):
    """Patient model"""
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    provider_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Personal Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    date_of_birth = Column(DateTime, nullable=False)
    gender = Column(String(20), nullable=False)
    blood_type = Column(String(5), nullable=True)
    
    # Contact Information
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    emergency_contact = Column(JSON, nullable=True)
    
    # Medical Information
    medical_history = Column(JSON, default=list)
    allergies = Column(JSON, default=list)
    medications = Column(JSON, default=list)
    chronic_conditions = Column(JSON, default=list)
    
    # FHIR Integration
    fhir_id = Column(String(100), nullable=True, index=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    provider = relationship("User", foreign_keys=[provider_id], back_populates="patients")
    health_records = relationship("HealthRecord", back_populates="patient")
    predictions = relationship("Prediction", back_populates="patient")
    vitals = relationship("VitalSigns", back_populates="patient")
    alerts = relationship("Alert", back_populates="patient")


class HealthRecord(Base):
    """Health record model for medical data"""
    __tablename__ = "health_records"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    record_type = Column(String(50), nullable=False)  # lab, imaging, visit, procedure
    
    # Record Data
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    data = Column(JSON, nullable=True)  # Flexible data storage
    
    # Source Information
    source = Column(String(100), nullable=True)  # EHR system name
    source_id = Column(String(100), nullable=True)
    
    # Dates
    record_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    patient = relationship("Patient", back_populates="health_records")
    
    # Indexes
    __table_args__ = (
        Index('idx_health_records_patient_date', 'patient_id', 'record_date'),
        Index('idx_health_records_type', 'record_type'),
    )


class VitalSigns(Base):
    """Vital signs model for real-time monitoring"""
    __tablename__ = "vital_signs"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    
    # Vital Signs
    heart_rate = Column(Integer, nullable=True)  # bpm
    blood_pressure_systolic = Column(Integer, nullable=True)  # mmHg
    blood_pressure_diastolic = Column(Integer, nullable=True)  # mmHg
    temperature = Column(Float, nullable=True)  # Celsius
    respiratory_rate = Column(Integer, nullable=True)  # breaths per minute
    oxygen_saturation = Column(Float, nullable=True)  # SpO2 %
    weight = Column(Float, nullable=True)  # kg
    height = Column(Float, nullable=True)  # cm
    bmi = Column(Float, nullable=True)
    
    # Source
    source_device = Column(String(100), nullable=True)
    
    # Timestamp
    measured_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    patient = relationship("Patient", back_populates="vitals")
    
    # Indexes
    __table_args__ = (
        Index('idx_vitals_patient_time', 'patient_id', 'measured_at'),
    )


class Prediction(Base):
    """AI prediction model"""
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    
    # Prediction Details
    prediction_type = Column(String(50), nullable=False)  # disease_risk, readmission, deterioration
    condition = Column(String(100), nullable=False)
    risk_level = Column(Enum(RiskLevel), nullable=False)
    risk_score = Column(Float, nullable=False)  # 0-100
    confidence = Column(Float, nullable=False)  # 0-1
    
    # Explanation
    factors = Column(JSON, default=list)  # Contributing factors
    explanation = Column(Text, nullable=True)
    recommendations = Column(JSON, default=list)
    
    # Model Information
    model_version = Column(String(50), nullable=True)
    
    # Status
    is_reviewed = Column(Boolean, default=False)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    predicted_at = Column(DateTime(timezone=True), server_default=func.now())
    valid_until = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    patient = relationship("Patient", back_populates="predictions")


class Alert(Base):
    """Alert model for critical notifications"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Alert Details
    alert_type = Column(String(50), nullable=False)  # vital_abnormal, prediction_high_risk, system
    severity = Column(Enum(RiskLevel), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    
    # Context
    context_data = Column(JSON, nullable=True)
    
    # Status
    status = Column(Enum(AlertStatus), default=AlertStatus.ACTIVE)
    
    # Acknowledgment
    acknowledged_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    patient = relationship("Patient", back_populates="alerts")
    user = relationship("User", foreign_keys=[user_id], back_populates="alerts")


class ChatMessage(Base):
    """Chat message model for AI chatbot"""
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_id = Column(String(100), nullable=False, index=True)
    
    # Message
    role = Column(String(20), nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    
    # Metadata
    context = Column(JSON, nullable=True)  # Patient context, etc.
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="chat_messages")
    
    # Indexes
    __table_args__ = (
        Index('idx_chat_session_time', 'session_id', 'created_at'),
    )


class AnalyticsReport(Base):
    """Analytics report model"""
    __tablename__ = "analytics_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String(50), nullable=False)
    title = Column(String(200), nullable=False)
    
    # Report Data
    data = Column(JSON, nullable=False)
    filters = Column(JSON, nullable=True)
    
    # Generation
    generated_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Period
    period_start = Column(DateTime, nullable=True)
    period_end = Column(DateTime, nullable=True)


class ModelPerformance(Base):
    """Model performance tracking"""
    __tablename__ = "model_performance"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False)
    model_version = Column(String(50), nullable=False)
    
    # Metrics
    accuracy = Column(Float, nullable=True)
    precision = Column(Float, nullable=True)
    recall = Column(Float, nullable=True)
    f1_score = Column(Float, nullable=True)
    auc_roc = Column(Float, nullable=True)
    
    # Evaluation
    evaluation_data_size = Column(Integer, nullable=True)
    evaluated_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Additional metrics
    metrics = Column(JSON, nullable=True)
