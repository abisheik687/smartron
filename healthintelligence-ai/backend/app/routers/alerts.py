"""
HealthIntelligence AI - Alerts Router
Critical notifications and alert management
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models import Alert, Patient, RiskLevel, AlertStatus
from app.schemas import AlertCreate, AlertResponse, AlertFilter, AlertAcknowledge, PaginatedResponse
from app.routers.auth import get_current_user, get_current_active_physician

router = APIRouter()


@router.get("", response_model=PaginatedResponse)
async def list_alerts(
    patient_id: Optional[int] = None,
    severity: Optional[RiskLevel] = None,
    status: Optional[AlertStatus] = None,
    alert_type: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """List alerts with filters"""
    query = select(Alert).order_by(desc(Alert.created_at))
    
    if patient_id:
        query = query.where(Alert.patient_id == patient_id)
    if severity:
        query = query.where(Alert.severity == severity)
    if status:
        query = query.where(Alert.status == status)
    if alert_type:
        query = query.where(Alert.alert_type == alert_type)
    
    # Count total
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar()
    
    # Apply pagination
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    alerts = result.scalars().all()
    
    return PaginatedResponse(
        items=[AlertResponse.model_validate(a) for a in alerts],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.get("/critical")
async def get_critical_alerts(
    limit: int = Query(10, ge=1, le=50),
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get critical and high priority active alerts"""
    result = await db.execute(
        select(Alert)
        .where(
            (Alert.severity.in_([RiskLevel.CRITICAL, RiskLevel.HIGH])) &
            (Alert.status == AlertStatus.ACTIVE)
        )
        .order_by(desc(Alert.created_at))
        .limit(limit)
    )
    alerts = result.scalars().all()
    
    return [AlertResponse.model_validate(a) for a in alerts]


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: int,
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get alert details"""
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return alert


@router.post("/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: int,
    data: AlertAcknowledge,
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Acknowledge an alert"""
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = AlertStatus.ACKNOWLEDGED
    alert.acknowledged_by = current_user.id
    alert.acknowledged_at = datetime.utcnow()
    alert.notes = data.notes
    
    await db.commit()
    
    return {"success": True, "message": "Alert acknowledged"}


@router.post("/{alert_id}/resolve")
async def resolve_alert(
    alert_id: int,
    notes: Optional[str] = None,
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Resolve an alert"""
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = AlertStatus.RESOLVED
    if notes:
        alert.notes = notes
    alert.resolved_at = datetime.utcnow()
    
    await db.commit()
    
    return {"success": True, "message": "Alert resolved"}


@router.get("/stats/summary")
async def get_alert_stats(
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get alert statistics"""
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Total active alerts
    active_result = await db.execute(
        select(func.count(Alert.id)).where(Alert.status == AlertStatus.ACTIVE)
    )
    active_count = active_result.scalar()
    
    # By severity (active)
    severity_result = await db.execute(
        select(Alert.severity, func.count(Alert.id))
        .where(Alert.status == AlertStatus.ACTIVE)
        .group_by(Alert.severity)
    )
    by_severity = {r[0].value: r[1] for r in severity_result.all()}
    
    # Today's alerts
    today_result = await db.execute(
        select(func.count(Alert.id)).where(Alert.created_at >= today)
    )
    today_count = today_result.scalar()
    
    # Unacknowledged critical
    unack_critical_result = await db.execute(
        select(func.count(Alert.id))
        .where(
            (Alert.severity == RiskLevel.CRITICAL) &
            (Alert.status == AlertStatus.ACTIVE)
        )
    )
    unack_critical = unack_critical_result.scalar()
    
    return {
        "active_alerts": active_count,
        "by_severity": by_severity,
        "today_total": today_count,
        "unacknowledged_critical": unack_critical,
        "requires_attention": unack_critical + by_severity.get("high", 0)
    }


@router.post("/bulk/acknowledge")
async def bulk_acknowledge_alerts(
    alert_ids: List[int],
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Acknowledge multiple alerts at once"""
    result = await db.execute(
        select(Alert).where(Alert.id.in_(alert_ids))
    )
    alerts = result.scalars().all()
    
    for alert in alerts:
        alert.status = AlertStatus.ACKNOWLEDGED
        alert.acknowledged_by = current_user.id
        alert.acknowledged_at = datetime.utcnow()
    
    await db.commit()
    
    return {
        "success": True,
        "message": f"Acknowledged {len(alerts)} alerts"
    }
