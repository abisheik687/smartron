"""
HealthIntelligence AI - Predictions Router
AI-powered health predictions and risk assessments
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List
import structlog
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Patient, Prediction, User, Alert, RiskLevel
from app.schemas import (
    PredictionCreate, PredictionResponse, PredictionRequest,
    BatchPredictionResponse, APIResponse
)
from app.routers.auth import get_current_user, get_current_active_physician
from app.services.ai_service import AIService

logger = structlog.get_logger()
router = APIRouter()

# Initialize AI service
ai_service = AIService()


@router.get("", response_model=List[PredictionResponse])
async def list_predictions(
    patient_id: int = None,
    prediction_type: str = None,
    limit: int = 50,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """List predictions with optional filters"""
    query = select(Prediction).order_by(desc(Prediction.predicted_at))
    
    if patient_id:
        query = query.where(Prediction.patient_id == patient_id)
    if prediction_type:
        query = query.where(Prediction.prediction_type == prediction_type)
    
    query = query.limit(limit)
    result = await db.execute(query)
    predictions = result.scalars().all()
    
    return predictions


@router.post("/generate", response_model=BatchPredictionResponse)
async def generate_predictions(
    request: PredictionRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Generate AI predictions for a patient"""
    # Get patient data
    result = await db.execute(
        select(Patient).where(Patient.id == request.patient_id)
    )
    patient = result.scalar_one_or_none()
    
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )
    
    # Get recent vitals
    vitals_result = await db.execute(
        select(Prediction).where(
            Prediction.patient_id == request.patient_id
        ).order_by(desc(Prediction.measured_at)).limit(10)
    )
    recent_vitals = vitals_result.scalars().all()
    
    # Prepare patient data for AI
    patient_data = {
        "patient_id": patient.id,
        "age": (datetime.now() - patient.date_of_birth).days // 365,
        "gender": patient.gender,
        "medical_history": patient.medical_history,
        "chronic_conditions": patient.chronic_conditions,
        "allergies": patient.allergies,
        "medications": patient.medications,
    }
    
    # Generate predictions using AI service
    predictions_list = []
    
    for pred_type in request.prediction_types:
        try:
            ai_prediction = await ai_service.generate_prediction(
                patient_data=patient_data,
                vitals_data=[v.__dict__ for v in recent_vitals],
                prediction_type=pred_type,
                include_explanation=request.include_explanation
            )
            
            # Create prediction record
            prediction = Prediction(
                patient_id=request.patient_id,
                prediction_type=pred_type,
                condition=ai_prediction["condition"],
                risk_level=RiskLevel(ai_prediction["risk_level"]),
                risk_score=ai_prediction["risk_score"],
                confidence=ai_prediction["confidence"],
                factors=ai_prediction.get("factors", []),
                explanation=ai_prediction.get("explanation"),
                recommendations=ai_prediction.get("recommendations", []),
                model_version=ai_prediction.get("model_version", "1.0.0"),
                valid_until=datetime.utcnow() + timedelta(days=30)
            )
            
            db.add(prediction)
            await db.commit()
            await db.refresh(prediction)
            predictions_list.append(prediction)
            
            # Create alert for high-risk predictions
            if prediction.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
                background_tasks.add_task(
                    create_risk_alert,
                    db,
                    request.patient_id,
                    prediction
                )
            
        except Exception as e:
            logger.error(
                "Prediction generation failed",
                patient_id=request.patient_id,
                prediction_type=pred_type,
                error=str(e)
            )
    
    logger.info(
        "Predictions generated",
        patient_id=request.patient_id,
        count=len(predictions_list),
        generated_by=current_user.id
    )
    
    return BatchPredictionResponse(
        patient_id=request.patient_id,
        predictions=predictions_list,
        generated_at=datetime.utcnow()
    )


async def create_risk_alert(db: AsyncSession, patient_id: int, prediction: Prediction):
    """Create alert for high-risk prediction"""
    alert = Alert(
        patient_id=patient_id,
        alert_type="prediction_high_risk",
        severity=prediction.risk_level,
        title=f"High Risk Alert: {prediction.condition}",
        message=f"Patient has {prediction.risk_level.value} risk ({prediction.risk_score:.1f}%) for {prediction.condition}",
        context_data={
            "prediction_id": prediction.id,
            "risk_score": prediction.risk_score,
            "factors": prediction.factors
        }
    )
    db.add(alert)
    await db.commit()


@router.get("/{prediction_id}", response_model=PredictionResponse)
async def get_prediction(
    prediction_id: int,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get specific prediction details"""
    result = await db.execute(
        select(Prediction).where(Prediction.id == prediction_id)
    )
    prediction = result.scalar_one_or_none()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found"
        )
    
    return prediction


@router.post("/{prediction_id}/review")
async def review_prediction(
    prediction_id: int,
    notes: str = None,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Mark prediction as reviewed by physician"""
    result = await db.execute(
        select(Prediction).where(Prediction.id == prediction_id)
    )
    prediction = result.scalar_one_or_none()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prediction not found"
        )
    
    prediction.is_reviewed = True
    prediction.reviewed_by = current_user.id
    prediction.reviewed_at = datetime.utcnow()
    
    await db.commit()
    
    logger.info(
        "Prediction reviewed",
        prediction_id=prediction_id,
        reviewed_by=current_user.id
    )
    
    return APIResponse(success=True, message="Prediction marked as reviewed")


@router.get("/patient/{patient_id}/risk-profile")
async def get_patient_risk_profile(
    patient_id: int,
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get comprehensive risk profile for patient"""
    # Get all recent predictions
    result = await db.execute(
        select(Prediction)
        .where(Prediction.patient_id == patient_id)
        .order_by(desc(Prediction.predicted_at))
    )
    predictions = result.scalars().all()
    
    if not predictions:
        return {
            "patient_id": patient_id,
            "overall_risk": "unknown",
            "risk_score": None,
            "conditions": [],
            "recommendations": []
        }
    
    # Calculate overall risk
    latest_predictions = {}
    for p in predictions:
        if p.condition not in latest_predictions:
            latest_predictions[p.condition] = p
    
    risk_scores = [p.risk_score for p in latest_predictions.values()]
    avg_risk = sum(risk_scores) / len(risk_scores)
    
    # Determine overall risk level
    if avg_risk >= 75:
        overall_risk = "critical"
    elif avg_risk >= 50:
        overall_risk = "high"
    elif avg_risk >= 25:
        overall_risk = "medium"
    else:
        overall_risk = "low"
    
    # Compile all recommendations
    all_recommendations = []
    for p in latest_predictions.values():
        if p.recommendations:
            all_recommendations.extend(p.recommendations)
    
    return {
        "patient_id": patient_id,
        "overall_risk": overall_risk,
        "risk_score": round(avg_risk, 2),
        "conditions": [
            {
                "condition": p.condition,
                "risk_level": p.risk_level.value,
                "risk_score": p.risk_score,
                "confidence": p.confidence,
                "predicted_at": p.predicted_at.isoformat()
            }
            for p in latest_predictions.values()
        ],
        "recommendations": list(set(all_recommendations))[:10]  # Top 10 unique recommendations
    }


@router.get("/models/performance")
async def get_model_performance(
    current_user: User = Depends(get_current_active_physician),
    db: AsyncSession = Depends(get_db)
):
    """Get AI model performance metrics"""
    # Return mock performance data (in production, query from ModelPerformance table)
    return {
        "models": [
            {
                "name": "disease_risk_predictor",
                "version": "1.0.0",
                "accuracy": 0.94,
                "precision": 0.92,
                "recall": 0.89,
                "f1_score": 0.90,
                "auc_roc": 0.96,
                "predictions_count": 15000,
                "last_evaluated": "2024-01-10T00:00:00Z"
            },
            {
                "name": "readmission_predictor",
                "version": "1.0.0",
                "accuracy": 0.91,
                "precision": 0.88,
                "recall": 0.85,
                "f1_score": 0.86,
                "auc_roc": 0.93,
                "predictions_count": 8200,
                "last_evaluated": "2024-01-10T00:00:00Z"
            },
            {
                "name": "deterioration_detector",
                "version": "1.0.0",
                "accuracy": 0.93,
                "precision": 0.90,
                "recall": 0.87,
                "f1_score": 0.88,
                "auc_roc": 0.95,
                "predictions_count": 10500,
                "last_evaluated": "2024-01-10T00:00:00Z"
            }
        ]
    }
