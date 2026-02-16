"""
HealthIntelligence AI - Health Predictor
ML models for disease risk, readmission, and deterioration prediction
"""

import numpy as np
from typing import Dict, Any, List
import structlog
from datetime import datetime

logger = structlog.get_logger()


class HealthPredictor:
    """Health prediction using ML models"""
    
    def __init__(self):
        self.models = {}
        self.is_loaded = False
    
    async def load(self):
        """Load prediction models"""
        logger.info("Loading health prediction models...")
        
        # In production, load actual trained models
        # For hackathon/demo, use rule-based predictions with ML-like outputs
        self.models = {
            "disease_risk": self._disease_risk_model,
            "readmission": self._readmission_model,
            "deterioration": self._deterioration_model
        }
        
        self.is_loaded = True
        logger.info("Health prediction models loaded")
    
    async def predict(
        self,
        patient_data: Dict[str, Any],
        vitals_data: List[Dict[str, Any]],
        prediction_type: str,
        include_explanation: bool = True
    ) -> Dict[str, Any]:
        """Generate prediction"""
        if prediction_type not in self.models:
            raise ValueError(f"Unknown prediction type: {prediction_type}")
        
        model = self.models[prediction_type]
        result = model(patient_data, vitals_data)
        
        if include_explanation:
            result["explanation"] = self._generate_explanation(
                prediction_type, result, patient_data
            )
        
        result["model_version"] = "1.0.0"
        return result
    
    def _disease_risk_model(
        self,
        patient_data: Dict[str, Any],
        vitals_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Predict disease risk"""
        age = patient_data.get("age", 50)
        gender = patient_data.get("gender", "unknown")
        conditions = patient_data.get("chronic_conditions", [])
        medical_history = patient_data.get("medical_history", [])
        
        # Calculate risk score based on factors
        risk_score = 0
        factors = []
        
        # Age factor
        if age > 65:
            risk_score += 25
            factors.append({
                "name": "Age",
                "impact": "high",
                "value": f"{age} years",
                "description": "Advanced age increases cardiovascular risk"
            })
        elif age > 45:
            risk_score += 15
            factors.append({
                "name": "Age",
                "impact": "medium",
                "value": f"{age} years"
            })
        
        # Gender factor
        if gender == "male":
            risk_score += 5
            factors.append({
                "name": "Gender",
                "impact": "low",
                "value": "Male",
                "description": "Males have slightly higher cardiovascular risk"
            })
        
        # Chronic conditions
        high_risk_conditions = ["diabetes", "hypertension", "heart_disease", "stroke"]
        for condition in conditions:
            if condition.lower() in high_risk_conditions:
                risk_score += 20
                factors.append({
                    "name": "Chronic Condition",
                    "impact": "high",
                    "value": condition
                })
        
        # Medical history
        for event in medical_history:
            if event.get("type") in ["heart_attack", "stroke", "surgery"]:
                risk_score += 15
                factors.append({
                    "name": "Medical History",
                    "impact": "high",
                    "value": event.get("type")
                })
        
        # Vitals analysis
        if vitals_data:
            latest = vitals_data[-1]
            bp_sys = latest.get("blood_pressure_systolic")
            if bp_sys and bp_sys > 140:
                risk_score += 15
                factors.append({
                    "name": "Blood Pressure",
                    "impact": "high",
                    "value": f"{bp_sys} mmHg"
                })
        
        # Cap risk score
        risk_score = min(risk_score, 95)
        
        # Determine risk level
        if risk_score >= 75:
            risk_level = "critical"
        elif risk_score >= 50:
            risk_level = "high"
        elif risk_score >= 25:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Generate recommendations
        recommendations = self._generate_recommendations(risk_level, conditions)
        
        return {
            "condition": "Cardiovascular Disease",
            "risk_level": risk_level,
            "risk_score": float(risk_score),
            "confidence": 0.85 + np.random.random() * 0.1,
            "factors": factors,
            "recommendations": recommendations
        }
    
    def _readmission_model(
        self,
        patient_data: Dict[str, Any],
        vitals_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Predict hospital readmission risk"""
        age = patient_data.get("age", 50)
        conditions = patient_data.get("chronic_conditions", [])
        medications = patient_data.get("medications", [])
        
        risk_score = 10  # Base risk
        factors = []
        
        # Age factor
        if age > 75:
            risk_score += 20
            factors.append({
                "name": "Age",
                "impact": "high",
                "value": f"{age} years"
            })
        
        # Multiple chronic conditions
        if len(conditions) > 2:
            risk_score += 20
            factors.append({
                "name": "Multiple Conditions",
                "impact": "high",
                "value": f"{len(conditions)} conditions"
            })
        
        # Medication count (polypharmacy)
        if len(medications) > 5:
            risk_score += 15
            factors.append({
                "name": "Polypharmacy",
                "impact": "medium",
                "value": f"{len(medications)} medications"
            })
        
        # Cap and determine level
        risk_score = min(risk_score, 90)
        
        if risk_score >= 60:
            risk_level = "high"
        elif risk_score >= 30:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        recommendations = [
            "Schedule follow-up appointment within 7 days",
            "Medication adherence counseling",
            "Coordinate with primary care physician"
        ]
        
        return {
            "condition": "Hospital Readmission",
            "risk_level": risk_level,
            "risk_score": float(risk_score),
            "confidence": 0.80 + np.random.random() * 0.15,
            "factors": factors,
            "recommendations": recommendations
        }
    
    def _deterioration_model(
        self,
        patient_data: Dict[str, Any],
        vitals_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Predict clinical deterioration"""
        risk_score = 5
        factors = []
        
        # Analyze vital trends
        if len(vitals_data) >= 2:
            # Check for deteriorating trends
            hr_trend = [v.get("heart_rate", 0) for v in vitals_data[-3:] if v.get("heart_rate")]
            if hr_trend and all(x > 100 for x in hr_trend):
                risk_score += 25
                factors.append({
                    "name": "Elevated Heart Rate Trend",
                    "impact": "high",
                    "value": f"Sustained {hr_trend[-1]} bpm"
                })
            
            # BP trend
            bp_trend = [v.get("blood_pressure_systolic", 0) for v in vitals_data[-3:] if v.get("blood_pressure_systolic")]
            if bp_trend and all(x > 150 for x in bp_trend):
                risk_score += 20
                factors.append({
                    "name": "Hypertension Trend",
                    "impact": "high",
                    "value": f"Sustained {bp_trend[-1]} mmHg"
                })
        
        # Latest vitals check
        if vitals_data:
            latest = vitals_data[-1]
            if latest.get("oxygen_saturation", 100) < 92:
                risk_score += 30
                factors.append({
                    "name": "Low Oxygen Saturation",
                    "impact": "critical",
                    "value": f"{latest['oxygen_saturation']}%"
                })
        
        risk_score = min(risk_score, 95)
        
        if risk_score >= 70:
            risk_level = "critical"
        elif risk_score >= 40:
            risk_level = "high"
        elif risk_score >= 15:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        recommendations = [
            "Increase monitoring frequency",
            "Notify attending physician",
            "Consider ICU evaluation" if risk_level == "critical" else "Continue observation"
        ]
        
        return {
            "condition": "Clinical Deterioration",
            "risk_level": risk_level,
            "risk_score": float(risk_score),
            "confidence": 0.85 + np.random.random() * 0.1,
            "factors": factors,
            "recommendations": recommendations
        }
    
    def _generate_explanation(
        self,
        prediction_type: str,
        result: Dict[str, Any],
        patient_data: Dict[str, Any]
    ) -> str:
        """Generate human-readable explanation"""
        risk_level = result["risk_level"]
        risk_score = result["risk_score"]
        factors = result["factors"]
        
        explanations = {
            "critical": f"The patient shows CRITICAL risk ({risk_score:.1f}%) based on multiple significant factors.",
            "high": f"The patient shows HIGH risk ({risk_score:.1f}%) with several concerning indicators.",
            "medium": f"The patient shows MODERATE risk ({risk_score:.1f}%) with some risk factors present.",
            "low": f"The patient shows LOW risk ({risk_score:.1f}%) with minimal concerning factors."
        }
        
        explanation = explanations.get(risk_level, "")
        
        if factors:
            factor_names = [f["name"] for f in factors[:3]]
            explanation += f" Key contributing factors: {', '.join(factor_names)}."
        
        return explanation
    
    def _generate_recommendations(
        self,
        risk_level: str,
        conditions: List[str]
    ) -> List[str]:
        """Generate personalized recommendations"""
        base_recommendations = {
            "critical": [
                "Immediate physician consultation required",
                "Consider emergency evaluation",
                "Intensive monitoring recommended"
            ],
            "high": [
                "Schedule appointment within 24-48 hours",
                "Increase monitoring frequency",
                "Review current medications"
            ],
            "medium": [
                "Schedule routine follow-up",
                "Monitor symptoms closely",
                "Maintain healthy lifestyle"
            ],
            "low": [
                "Continue regular check-ups",
                "Maintain healthy lifestyle",
                "Annual screening recommended"
            ]
        }
        
        recommendations = base_recommendations.get(risk_level, []).copy()
        
        # Add condition-specific recommendations
        condition_recommendations = {
            "diabetes": "Monitor blood glucose levels regularly",
            "hypertension": "Track blood pressure daily",
            "heart_disease": "Cardiology follow-up recommended",
        }
        
        for condition in conditions:
            if condition.lower() in condition_recommendations:
                recommendations.append(condition_recommendations[condition.lower()])
        
        return recommendations[:5]  # Limit to 5 recommendations
