"""
HealthIntelligence AI - Monitoring Router
Real-time patient monitoring and vital signs
"""

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from typing import List
from datetime import datetime, timedelta
import structlog
import asyncio

from app.database import get_db
from app.models import Patient, VitalSigns, Alert, RiskLevel
from app.schemas import (
    VitalSignsCreate, VitalSignsResponse, 
    MonitoringStatus, RealTimeData
)
from app.routers.auth import get_current_active_physician
from app.websocket.connection_manager import ConnectionManager

logger = structlog.get_logger()
router = APIRouter()

# WebSocket connection manager
manager = ConnectionManager()


@router.get("/patients/{patient_id}/vitals/latest")
async def get_latest_vitals(
    patient_id: int,
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get latest vital signs for patient"""
    result = await db.execute(
        select(VitalSigns)
        .where(VitalSigns.patient_id == patient_id)
        .order_by(desc(VitalSigns.measured_at))
        .limit(1)
    )
    vitals = result.scalar_one_or_none()
    
    if not vitals:
        raise HTTPException(status_code=404, detail="No vitals found")
    
    return VitalSignsResponse.model_validate(vitals)


@router.get("/patients/{patient_id}/vitals/history")
async def get_vitals_history(
    patient_id: int,
    hours: int = 24,
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get vital signs history for specified time period"""
    since = datetime.utcnow() - timedelta(hours=hours)
    
    result = await db.execute(
        select(VitalSigns)
        .where(
            (VitalSigns.patient_id == patient_id) &
            (VitalSigns.measured_at >= since)
        )
        .order_by(VitalSigns.measured_at)
    )
    vitals = result.scalars().all()
    
    return [VitalSignsResponse.model_validate(v) for v in vitals]


@router.post("/vitals")
async def submit_vitals(
    data: VitalSignsCreate,
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Submit new vital signs (from device or manual entry)"""
    # Verify patient exists
    result = await db.execute(
        select(Patient).where(Patient.id == data.patient_id)
    )
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Calculate BMI
    bmi = None
    if data.weight and data.height:
        height_m = data.height / 100
        bmi = round(data.weight / (height_m ** 2), 2)
    
    vitals = VitalSigns(
        patient_id=data.patient_id,
        heart_rate=data.heart_rate,
        blood_pressure_systolic=data.blood_pressure_systolic,
        blood_pressure_diastolic=data.blood_pressure_diastolic,
        temperature=data.temperature,
        respiratory_rate=data.respiratory_rate,
        oxygen_saturation=data.oxygen_saturation,
        weight=data.weight,
        height=data.height,
        bmi=bmi,
        source_device=data.source_device,
        measured_at=data.measured_at or datetime.utcnow(),
    )
    
    db.add(vitals)
    await db.commit()
    await db.refresh(vitals)
    
    # Check for abnormal vitals and create alerts
    await check_vital_alerts(db, vitals, patient)
    
    # Broadcast to connected clients
    await manager.broadcast_to_patient(
        data.patient_id,
        {
            "type": "vitals_update",
            "data": VitalSignsResponse.model_validate(vitals).model_dump()
        }
    )
    
    return VitalSignsResponse.model_validate(vitals)


async def check_vital_alerts(db: AsyncSession, vitals: VitalSigns, patient: Patient):
    """Check vitals for abnormal values and create alerts"""
    alerts = []
    
    # Heart rate check
    if vitals.heart_rate:
        if vitals.heart_rate > 120:
            alerts.append({
                "severity": RiskLevel.HIGH,
                "title": "Tachycardia Detected",
                "message": f"Heart rate {vitals.heart_rate} bpm is above normal range"
            })
        elif vitals.heart_rate < 50:
            alerts.append({
                "severity": RiskLevel.MEDIUM,
                "title": "Bradycardia Detected",
                "message": f"Heart rate {vitals.heart_rate} bpm is below normal range"
            })
    
    # Blood pressure check
    if vitals.blood_pressure_systolic and vitals.blood_pressure_diastolic:
        if vitals.blood_pressure_systolic > 180 or vitals.blood_pressure_diastolic > 120:
            alerts.append({
                "severity": RiskLevel.CRITICAL,
                "title": "Hypertensive Crisis",
                "message": f"Blood pressure {vitals.blood_pressure_systolic}/{vitals.blood_pressure_diastolic} mmHg requires immediate attention"
            })
        elif vitals.blood_pressure_systolic > 140 or vitals.blood_pressure_diastolic > 90:
            alerts.append({
                "severity": RiskLevel.MEDIUM,
                "title": "Hypertension Detected",
                "message": f"Blood pressure {vitals.blood_pressure_systolic}/{vitals.blood_pressure_diastolic} mmHg is elevated"
            })
    
    # Oxygen saturation check
    if vitals.oxygen_saturation and vitals.oxygen_saturation < 90:
        alerts.append({
            "severity": RiskLevel.CRITICAL,
            "title": "Hypoxemia Detected",
            "message": f"Oxygen saturation {vitals.oxygen_saturation}% is critically low"
        })
    elif vitals.oxygen_saturation and vitals.oxygen_saturation < 95:
        alerts.append({
            "severity": RiskLevel.HIGH,
            "title": "Low Oxygen Saturation",
            "message": f"Oxygen saturation {vitals.oxygen_saturation}% is below normal"
        })
    
    # Temperature check
    if vitals.temperature:
        if vitals.temperature > 39.5:
            alerts.append({
                "severity": RiskLevel.HIGH,
                "title": "High Fever",
                "message": f"Temperature {vitals.temperature}°C indicates high fever"
            })
        elif vitals.temperature < 35:
            alerts.append({
                "severity": RiskLevel.CRITICAL,
                "title": "Hypothermia Detected",
                "message": f"Temperature {vitals.temperature}°C is critically low"
            })
    
    # Create alerts
    for alert_data in alerts:
        alert = Alert(
            patient_id=patient.id,
            alert_type="vital_abnormal",
            **alert_data,
            context_data={
                "vitals_id": vitals.id,
                "measured_at": vitals.measured_at.isoformat()
            }
        )
        db.add(alert)
    
    if alerts:
        await db.commit()


@router.get("/patients/{patient_id}/status")
async def get_monitoring_status(
    patient_id: int,
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get monitoring status for patient"""
    # Get latest vitals
    result = await db.execute(
        select(VitalSigns)
        .where(VitalSigns.patient_id == patient_id)
        .order_by(desc(VitalSigns.measured_at))
        .limit(1)
    )
    latest_vitals = result.scalar_one_or_none()
    
    # Check if monitoring is active (vitals within last 5 minutes)
    is_monitoring = False
    last_update = None
    if latest_vitals:
        last_update = latest_vitals.measured_at
        is_monitoring = (datetime.utcnow() - last_update).total_seconds() < 300
    
    return MonitoringStatus(
        patient_id=patient_id,
        is_monitoring=is_monitoring,
        last_update=last_update,
        device_status="connected" if is_monitoring else "disconnected"
    )


@router.get("/dashboard/active")
async def get_active_monitoring(
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get all actively monitored patients"""
    since = datetime.utcnow() - timedelta(minutes=5)
    
    result = await db.execute(
        select(VitalSigns.patient_id, func.max(VitalSigns.measured_at).label("last_update"))
        .where(VitalSigns.measured_at >= since)
        .group_by(VitalSigns.patient_id)
    )
    active_monitors = result.all()
    
    # Get patient details
    patient_ids = [m.patient_id for m in active_monitors]
    
    patients_result = await db.execute(
        select(Patient).where(Patient.id.in_(patient_ids))
    )
    patients = {p.id: p for p in patients_result.scalars().all()}
    
    return [
        {
            "patient_id": m.patient_id,
            "patient_name": f"{patients[m.patient_id].first_name} {patients[m.patient_id].last_name}" if m.patient_id in patients else "Unknown",
            "last_update": m.last_update.isoformat(),
            "status": "active"
        }
        for m in active_monitors
    ]


# WebSocket endpoint for real-time monitoring
@router.websocket("/ws/realtime/{patient_id}")
async def realtime_websocket(websocket: WebSocket, patient_id: int):
    await manager.connect_to_patient(websocket, patient_id)
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            # Could handle device commands here
    except WebSocketDisconnect:
        manager.disconnect_from_patient(websocket, patient_id)
