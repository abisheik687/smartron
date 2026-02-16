"""
HealthIntelligence AI - Analytics Router
Dashboard metrics and analytics
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_
from typing import Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Patient, Prediction, Alert, VitalSigns, User
from app.schemas import AnalyticsDashboard, TimeSeriesData, DashboardMetrics
from app.routers.auth import get_current_active_physician

router = APIRouter()


@router.get("/dashboard", response_model=AnalyticsDashboard)
async def get_dashboard(
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get main dashboard analytics"""
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Total patients
    patients_result = await db.execute(select(func.count(Patient.id)))
    total_patients = patients_result.scalar()
    
    # Active monitors (vitals in last 5 minutes)
    five_min_ago = datetime.utcnow() - timedelta(minutes=5)
    monitors_result = await db.execute(
        select(func.count(func.distinct(VitalSigns.patient_id)))
        .where(VitalSigns.measured_at >= five_min_ago)
    )
    active_monitors = monitors_result.scalar()
    
    # Predictions today
    predictions_result = await db.execute(
        select(func.count(Prediction.id))
        .where(Prediction.predicted_at >= today)
    )
    predictions_today = predictions_result.scalar()
    
    # Alerts today
    alerts_result = await db.execute(
        select(func.count(Alert.id))
        .where(Alert.created_at >= today)
    )
    alerts_today = alerts_result.scalar()
    
    # Critical alerts
    critical_alerts_result = await db.execute(
        select(func.count(Alert.id))
        .where(
            (Alert.created_at >= today) &
            (Alert.severity == "critical") &
            (Alert.status == "active")
        )
    )
    critical_alerts = critical_alerts_result.scalar()
    
    # Average risk score
    avg_risk_result = await db.execute(
        select(func.avg(Prediction.risk_score))
        .where(Prediction.predicted_at >= today)
    )
    avg_risk = avg_risk_result.scalar() or 0
    
    metrics = DashboardMetrics(
        total_patients=total_patients,
        active_monitors=active_monitors,
        predictions_today=predictions_today,
        alerts_today=alerts_today,
        critical_alerts=critical_alerts,
        avg_risk_score=round(avg_risk, 2)
    )
    
    # Risk distribution
    risk_dist = await get_risk_distribution(db)
    
    # Predictions over time (last 7 days)
    predictions_time = await get_predictions_over_time(db, days=7)
    
    # Alerts over time
    alerts_time = await get_alerts_over_time(db, days=7)
    
    # Top conditions
    top_conditions = await get_top_conditions(db)
    
    # Recent predictions
    recent_predictions_result = await db.execute(
        select(Prediction)
        .order_by(desc(Prediction.predicted_at))
        .limit(5)
    )
    recent_predictions = recent_predictions_result.scalars().all()
    
    return AnalyticsDashboard(
        metrics=metrics,
        risk_distribution=risk_dist,
        predictions_over_time=predictions_time,
        alerts_over_time=alerts_time,
        top_conditions=top_conditions,
        recent_predictions=recent_predictions
    )


async def get_risk_distribution(db: AsyncSession):
    """Get distribution of risk levels"""
    result = await db.execute(
        select(Prediction.risk_level, func.count(Prediction.id))
        .group_by(Prediction.risk_level)
    )
    counts = {r[0].value: r[1] for r in result.all()}
    
    return {
        "low": counts.get("low", 0),
        "medium": counts.get("medium", 0),
        "high": counts.get("high", 0),
        "critical": counts.get("critical", 0)
    }


async def get_predictions_over_time(db: AsyncSession, days: int = 7):
    """Get predictions count over time"""
    since = datetime.utcnow() - timedelta(days=days)
    
    result = await db.execute(
        select(
            func.date(Prediction.predicted_at).label("date"),
            func.count(Prediction.id).label("count")
        )
        .where(Prediction.predicted_at >= since)
        .group_by(func.date(Prediction.predicted_at))
        .order_by("date")
    )
    
    return [
        TimeSeriesData(
            timestamp=datetime.combine(r.date, datetime.min.time()),
            value=r.count,
            label="predictions"
        )
        for r in result.all()
    ]


async def get_alerts_over_time(db: AsyncSession, days: int = 7):
    """Get alerts count over time"""
    since = datetime.utcnow() - timedelta(days=days)
    
    result = await db.execute(
        select(
            func.date(Alert.created_at).label("date"),
            func.count(Alert.id).label("count")
        )
        .where(Alert.created_at >= since)
        .group_by(func.date(Alert.created_at))
        .order_by("date")
    )
    
    return [
        TimeSeriesData(
            timestamp=datetime.combine(r.date, datetime.min.time()),
            value=r.count,
            label="alerts"
        )
        for r in result.all()
    ]


async def get_top_conditions(db: AsyncSession):
    """Get most predicted conditions"""
    result = await db.execute(
        select(
            Prediction.condition,
            func.count(Prediction.id).label("count"),
            func.avg(Prediction.risk_score).label("avg_risk")
        )
        .group_by(Prediction.condition)
        .order_by(desc("count"))
        .limit(5)
    )
    
    return [
        {
            "condition": r.condition,
            "count": r.count,
            "avg_risk": round(r.avg_risk, 2)
        }
        for r in result.all()
    ]


@router.get("/patients/summary")
async def get_patients_summary(
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get patient population summary"""
    # Total by gender
    gender_result = await db.execute(
        select(Patient.gender, func.count(Patient.id))
        .group_by(Patient.gender)
    )
    gender_dist = {r[0]: r[1] for r in gender_result.all()}
    
    # Age distribution
    age_ranges = [
        ("0-18", 0, 18),
        ("19-35", 19, 35),
        ("36-50", 36, 50),
        ("51-65", 51, 65),
        ("65+", 65, 150)
    ]
    
    age_dist = {}
    for label, min_age, max_age in age_ranges:
        count_result = await db.execute(
            select(func.count(Patient.id))
            .where(
                (func.extract('year', func.age(Patient.date_of_birth)) >= min_age) &
                (func.extract('year', func.age(Patient.date_of_birth)) < max_age)
            )
        )
        age_dist[label] = count_result.scalar()
    
    # Chronic conditions
    conditions_result = await db.execute(
        select(func.unnest(Patient.chronic_conditions).label("condition"))
        .subquery()
    )
    
    from sqlalchemy import text
    top_conditions_result = await db.execute(
        text("""
            SELECT condition, COUNT(*) as count
            FROM patients,
            UNNEST(chronic_conditions) as condition
            GROUP BY condition
            ORDER BY count DESC
            LIMIT 5
        """)
    )
    top_conditions = [{"condition": r[0], "count": r[1]} for r in top_conditions_result.all()]
    
    return {
        "total_patients": sum(gender_dist.values()),
        "gender_distribution": gender_dist,
        "age_distribution": age_dist,
        "top_chronic_conditions": top_conditions
    }


@router.get("/predictions/trends")
async def get_prediction_trends(
    days: int = Query(30, ge=1, le=365),
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get prediction trends over time"""
    since = datetime.utcnow() - timedelta(days=days)
    
    result = await db.execute(
        select(
            func.date(Prediction.predicted_at).label("date"),
            Prediction.prediction_type,
            func.count(Prediction.id).label("count"),
            func.avg(Prediction.risk_score).label("avg_risk")
        )
        .where(Prediction.predicted_at >= since)
        .group_by(func.date(Prediction.predicted_at), Prediction.prediction_type)
        .order_by("date")
    )
    
    trends = {}
    for r in result.all():
        date_str = r.date.isoformat()
        if date_str not in trends:
            trends[date_str] = {"date": date_str}
        trends[date_str][r.prediction_type] = {
            "count": r.count,
            "avg_risk": round(r.avg_risk, 2)
        }
    
    return list(trends.values())


@router.get("/alerts/summary")
async def get_alerts_summary(
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get alerts summary statistics"""
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # By severity
    severity_result = await db.execute(
        select(Alert.severity, func.count(Alert.id))
        .where(Alert.created_at >= today)
        .group_by(Alert.severity)
    )
    by_severity = {r[0].value: r[1] for r in severity_result.all()}
    
    # By type
    type_result = await db.execute(
        select(Alert.alert_type, func.count(Alert.id))
        .where(Alert.created_at >= today)
        .group_by(Alert.alert_type)
    )
    by_type = {r[0]: r[1] for r in type_result.all()}
    
    # Response time (time to acknowledge)
    response_result = await db.execute(
        select(
            func.avg(
                func.extract('epoch', Alert.acknowledged_at - Alert.created_at)
            )
        )
        .where(
            (Alert.acknowledged_at.isnot(None)) &
            (Alert.created_at >= today)
        )
    )
    avg_response_time = response_result.scalar()
    
    return {
        "total_today": sum(by_severity.values()),
        "by_severity": by_severity,
        "by_type": by_type,
        "avg_response_time_seconds": round(avg_response_time, 2) if avg_response_time else None,
        "pending_alerts": by_severity.get("critical", 0) + by_severity.get("high", 0)
    }


@router.get("/reports/population-health")
async def get_population_health_report(
    period_start: Optional[datetime] = None,
    period_end: Optional[datetime] = None,
    current_user = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get population health report"""
    if not period_start:
        period_start = datetime.utcnow() - timedelta(days=30)
    if not period_end:
        period_end = datetime.utcnow()
    
    # High-risk patients count
    high_risk_result = await db.execute(
        select(func.count(func.distinct(Prediction.patient_id)))
        .where(
            (Prediction.predicted_at >= period_start) &
            (Prediction.predicted_at <= period_end) &
            (Prediction.risk_level.in_(["high", "critical"]))
        )
    )
    high_risk_patients = high_risk_result.scalar()
    
    # Average vitals
    vitals_result = await db.execute(
        select(
            func.avg(VitalSigns.heart_rate).label("avg_hr"),
            func.avg(VitalSigns.blood_pressure_systolic).label("avg_bp_sys"),
            func.avg(VitalSigns.blood_pressure_diastolic).label("avg_bp_dia"),
            func.avg(VitalSigns.oxygen_saturation).label("avg_spo2"),
            func.avg(VitalSigns.temperature).label("avg_temp")
        )
        .where(
            (VitalSigns.measured_at >= period_start) &
            (VitalSigns.measured_at <= period_end)
        )
    )
    vitals_avg = vitals_result.one()
    
    return {
        "period": {
            "start": period_start.isoformat(),
            "end": period_end.isoformat()
        },
        "high_risk_patients": high_risk_patients,
        "average_vitals": {
            "heart_rate": round(vitals_avg.avg_hr, 1) if vitals_avg.avg_hr else None,
            "blood_pressure_systolic": round(vitals_avg.avg_bp_sys, 1) if vitals_avg.avg_bp_sys else None,
            "blood_pressure_diastolic": round(vitals_avg.avg_bp_dia, 1) if vitals_avg.avg_bp_dia else None,
            "oxygen_saturation": round(vitals_avg.avg_spo2, 1) if vitals_avg.avg_spo2 else None,
            "temperature": round(vitals_avg.avg_temp, 1) if vitals_avg.avg_temp else None,
        },
        "interventions": {
            "predictions_generated": 0,
            "alerts_triggered": 0,
            "early_interventions": 0
        }
    }
