"""
HealthIntelligence AI - Patients Router
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from sqlalchemy.orm import selectinload
from typing import List, Optional
import structlog

from app.database import get_db
from app.models import Patient, User, UserRole, VitalSigns, Prediction, Alert
from app.schemas import (
    PatientCreate, PatientUpdate, PatientResponse, PatientDetailResponse,
    VitalSignsCreate, VitalSignsResponse, PaginatedResponse, APIResponse
)
from app.routers.auth import get_current_user, get_current_active_physician

logger = structlog.get_logger()
router = APIRouter()


@router.get("", response_model=PaginatedResponse)
async def list_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """List all patients with pagination"""
    query = select(Patient)
    
    # Apply filters
    if search:
        query = query.where(
            (Patient.first_name.ilike(f"%{search}%")) |
            (Patient.last_name.ilike(f"%{search}%")) |
            (Patient.email.ilike(f"%{search}%"))
        )
    
    if is_active is not None:
        query = query.where(Patient.is_active == is_active)
    
    # Count total
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar()
    
    # Apply pagination
    query = query.order_by(desc(Patient.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    patients = result.scalars().all()
    
    return PaginatedResponse(
        items=[PatientResponse.model_validate(p) for p in patients],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    patient_data: PatientCreate,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Create new patient"""
    new_patient = Patient(
        **patient_data.model_dump(),
        provider_id=current_user.id
    )
    
    db.add(new_patient)
    await db.commit()
    await db.refresh(new_patient)
    
    logger.info(
        "Patient created",
        patient_id=new_patient.id,
        created_by=current_user.id
    )
    
    return new_patient


@router.get("/{patient_id}", response_model=PatientDetailResponse)
async def get_patient(
    patient_id: int,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get patient details"""
    result = await db.execute(
        select(Patient)
        .options(
            selectinload(Patient.vitals),
            selectinload(Patient.predictions),
            selectinload(Patient.alerts)
        )
        .where(Patient.id == patient_id)
    )
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Build response with recent data
    response_data = PatientResponse.model_validate(patient).model_dump()
    
    # Add recent vitals (last 5)
    recent_vitals = sorted(
        patient.vitals,
        key=lambda x: x.measured_at,
        reverse=True
    )[:5]
    response_data["recent_vitals"] = [
        VitalSignsResponse.model_validate(v).model_dump() for v in recent_vitals
    ]
    
    # Add recent predictions (last 5)
    recent_predictions = sorted(
        patient.predictions,
        key=lambda x: x.predicted_at,
        reverse=True
    )[:5]
    response_data["recent_predictions"] = [
        {
            "id": p.id,
            "condition": p.condition,
            "risk_level": p.risk_level.value,
            "risk_score": p.risk_score,
            "predicted_at": p.predicted_at.isoformat()
        }
        for p in recent_predictions
    ]
    
    # Add active alerts
    active_alerts = [a for a in patient.alerts if a.status.value == "active"]
    response_data["active_alerts"] = [
        {
            "id": a.id,
            "severity": a.severity.value,
            "title": a.title,
            "created_at": a.created_at.isoformat()
        }
        for a in active_alerts
    ]
    
    return PatientDetailResponse(**response_data)


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: int,
    patient_data: PatientUpdate,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Update patient information"""
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Update fields
    update_data = patient_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(patient, field, value)
    
    await db.commit()
    await db.refresh(patient)
    
    logger.info(
        "Patient updated",
        patient_id=patient.id,
        updated_by=current_user.id
    )
    
    return patient


@router.delete("/{patient_id}")
async def delete_patient(
    patient_id: int,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Soft delete patient"""
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    patient.is_active = False
    await db.commit()
    
    logger.info(
        "Patient deactivated",
        patient_id=patient.id,
        deactivated_by=current_user.id
    )
    
    return APIResponse(success=True, message="Patient deactivated successfully")


# ============== Vital Signs Endpoints ==============

@router.get("/{patient_id}/vitals", response_model=List[VitalSignsResponse])
async def get_patient_vitals(
    patient_id: int,
    limit: int = Query(50, ge=1, le=1000),
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get patient vital signs history"""
    result = await db.execute(
        select(VitalSigns)
        .where(VitalSigns.patient_id == patient_id)
        .order_by(desc(VitalSigns.measured_at))
        .limit(limit)
    )
    vitals = result.scalars().all()
    
    return vitals


@router.post("/{patient_id}/vitals", response_model=VitalSignsResponse)
async def add_vital_signs(
    patient_id: int,
    vitals_data: VitalSignsCreate,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Add vital signs for patient"""
    # Verify patient exists
    result = await db.execute(select(Patient).where(Patient.id == patient_id))
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Calculate BMI if weight and height provided
    bmi = None
    if vitals_data.weight and vitals_data.height:
        height_m = vitals_data.height / 100
        bmi = round(vitals_data.weight / (height_m ** 2), 2)
    
    new_vitals = VitalSigns(
        patient_id=patient_id,
        heart_rate=vitals_data.heart_rate,
        blood_pressure_systolic=vitals_data.blood_pressure_systolic,
        blood_pressure_diastolic=vitals_data.blood_pressure_diastolic,
        temperature=vitals_data.temperature,
        respiratory_rate=vitals_data.respiratory_rate,
        oxygen_saturation=vitals_data.oxygen_saturation,
        weight=vitals_data.weight,
        height=vitals_data.height,
        bmi=bmi,
        source_device=vitals_data.source_device,
        measured_at=vitals_data.measured_at,
    )
    
    db.add(new_vitals)
    await db.commit()
    await db.refresh(new_vitals)
    
    logger.info(
        "Vital signs added",
        patient_id=patient_id,
        added_by=current_user.id
    )
    
    return new_vitals


@router.get("/{patient_id}/summary")
async def get_patient_summary(
    patient_id: int,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get patient health summary"""
    result = await db.execute(
        select(Patient)
        .options(
            selectinload(Patient.vitals),
            selectinload(Patient.predictions),
            selectinload(Patient.alerts)
        )
        .where(Patient.id == patient_id)
    )
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Calculate summary statistics
    latest_vitals = None
    if patient.vitals:
        latest_vitals = max(patient.vitals, key=lambda x: x.measured_at)
    
    active_predictions = [p for p in patient.predictions if not p.is_reviewed]
    critical_alerts = [a for a in patient.alerts if a.severity.value == "critical" and a.status.value == "active"]
    
    return {
        "patient_id": patient_id,
        "name": f"{patient.first_name} {patient.last_name}",
        "age": (datetime.now() - patient.date_of_birth).days // 365,
        "latest_vitals": VitalSignsResponse.model_validate(latest_vitals) if latest_vitals else None,
        "active_predictions_count": len(active_predictions),
        "critical_alerts_count": len(critical_alerts),
        "chronic_conditions": patient.chronic_conditions,
        "medications_count": len(patient.medications) if patient.medications else 0,
    }
