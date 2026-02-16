"""
HealthIntelligence AI - Pydantic Schemas
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============== Enums ==============

class UserRole(str, Enum):
    ADMIN = "admin"
    PHYSICIAN = "physician"
    NURSE = "nurse"
    PATIENT = "patient"
    RESEARCHER = "researcher"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


# ============== User Schemas ==============

class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    role: UserRole = UserRole.PATIENT
    phone: Optional[str] = None
    department: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


# ============== Patient Schemas ==============

class PatientBase(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: datetime
    gender: str
    blood_type: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[Dict[str, Any]] = None
    medical_history: Optional[List[Dict[str, Any]]] = []
    allergies: Optional[List[str]] = []
    medications: Optional[List[Dict[str, Any]]] = []
    chronic_conditions: Optional[List[str]] = []


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[Dict[str, Any]] = None
    medical_history: Optional[List[Dict[str, Any]]] = None
    allergies: Optional[List[str]] = None
    medications: Optional[List[Dict[str, Any]]] = None
    chronic_conditions: Optional[List[str]] = None
    is_active: Optional[bool] = None


class PatientResponse(PatientBase):
    id: int
    provider_id: Optional[int] = None
    fhir_id: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool
    
    class Config:
        from_attributes = True


class PatientDetailResponse(PatientResponse):
    recent_vitals: Optional[List[Dict[str, Any]]] = []
    recent_predictions: Optional[List[Dict[str, Any]]] = []
    active_alerts: Optional[List[Dict[str, Any]]] = []


# ============== Vital Signs Schemas ==============

class VitalSignsBase(BaseModel):
    heart_rate: Optional[int] = Field(None, ge=30, le=250)
    blood_pressure_systolic: Optional[int] = Field(None, ge=60, le=300)
    blood_pressure_diastolic: Optional[int] = Field(None, ge=30, le=200)
    temperature: Optional[float] = Field(None, ge=30, le=45)
    respiratory_rate: Optional[int] = Field(None, ge=5, le=60)
    oxygen_saturation: Optional[float] = Field(None, ge=70, le=100)
    weight: Optional[float] = Field(None, ge=0, le=500)
    height: Optional[float] = Field(None, ge=0, le=300)
    source_device: Optional[str] = None


class VitalSignsCreate(VitalSignsBase):
    patient_id: int
    measured_at: datetime


class VitalSignsResponse(VitalSignsBase):
    id: int
    patient_id: int
    bmi: Optional[float] = None
    measured_at: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


class VitalSignsBatchCreate(BaseModel):
    patient_id: int
    vitals: List[VitalSignsCreate]


# ============== Prediction Schemas ==============

class PredictionBase(BaseModel):
    prediction_type: str
    condition: str
    risk_level: RiskLevel
    risk_score: float = Field(..., ge=0, le=100)
    confidence: float = Field(..., ge=0, le=1)
    factors: Optional[List[Dict[str, Any]]] = []
    explanation: Optional[str] = None
    recommendations: Optional[List[str]] = []


class PredictionCreate(PredictionBase):
    patient_id: int
    model_version: Optional[str] = None


class PredictionResponse(PredictionBase):
    id: int
    patient_id: int
    model_version: Optional[str] = None
    is_reviewed: bool
    reviewed_by: Optional[int] = None
    reviewed_at: Optional[datetime] = None
    predicted_at: datetime
    valid_until: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class PredictionRequest(BaseModel):
    patient_id: int
    prediction_types: Optional[List[str]] = ["disease_risk", "readmission"]
    include_explanation: bool = True


class BatchPredictionResponse(BaseModel):
    patient_id: int
    predictions: List[PredictionResponse]
    generated_at: datetime


# ============== Alert Schemas ==============

class AlertBase(BaseModel):
    alert_type: str
    severity: RiskLevel
    title: str
    message: str
    context_data: Optional[Dict[str, Any]] = None


class AlertCreate(AlertBase):
    patient_id: int
    user_id: Optional[int] = None


class AlertResponse(AlertBase):
    id: int
    patient_id: int
    user_id: Optional[int] = None
    status: AlertStatus
    acknowledged_by: Optional[int] = None
    acknowledged_at: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class AlertAcknowledge(BaseModel):
    notes: Optional[str] = None


class AlertFilter(BaseModel):
    patient_id: Optional[int] = None
    severity: Optional[RiskLevel] = None
    status: Optional[AlertStatus] = None
    alert_type: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None


# ============== Health Record Schemas ==============

class HealthRecordBase(BaseModel):
    record_type: str
    title: str
    description: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    source: Optional[str] = None
    record_date: datetime


class HealthRecordCreate(HealthRecordBase):
    patient_id: int


class HealthRecordResponse(HealthRecordBase):
    id: int
    patient_id: int
    source_id: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============== Chatbot Schemas ==============

class ChatMessageBase(BaseModel):
    role: str
    content: str


class ChatMessageCreate(BaseModel):
    message: str
    patient_id: Optional[int] = None
    session_id: Optional[str] = None


class ChatMessageResponse(ChatMessageBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatSessionResponse(BaseModel):
    session_id: str
    messages: List[ChatMessageResponse]
    created_at: datetime


# ============== Analytics Schemas ==============

class DashboardMetrics(BaseModel):
    total_patients: int
    active_monitors: int
    predictions_today: int
    alerts_today: int
    critical_alerts: int
    avg_risk_score: float


class RiskDistribution(BaseModel):
    low: int
    medium: int
    high: int
    critical: int


class TimeSeriesData(BaseModel):
    timestamp: datetime
    value: float
    label: Optional[str] = None


class AnalyticsDashboard(BaseModel):
    metrics: DashboardMetrics
    risk_distribution: RiskDistribution
    predictions_over_time: List[TimeSeriesData]
    alerts_over_time: List[TimeSeriesData]
    top_conditions: List[Dict[str, Any]]
    recent_predictions: List[PredictionResponse]


class ReportRequest(BaseModel):
    report_type: str
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    filters: Optional[Dict[str, Any]] = None


# ============== Monitoring Schemas ==============

class DeviceRegistration(BaseModel):
    device_id: str
    device_type: str
    patient_id: int


class RealTimeData(BaseModel):
    patient_id: int
    vitals: VitalSignsBase
    timestamp: datetime


class MonitoringStatus(BaseModel):
    patient_id: int
    is_monitoring: bool
    last_update: Optional[datetime] = None
    device_status: str


# ============== API Response Schemas ==============

class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int


class ErrorResponse(BaseModel):
    success: bool = False
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
