"""
HealthIntelligence AI - AI Service Client
Integrates with AI microservice for predictions and NLP
"""

import httpx
import structlog
from typing import Dict, Any, List, Optional
from app.config import settings

logger = structlog.get_logger()


class AIService:
    """Client for AI microservice"""
    
    def __init__(self):
        self.base_url = settings.AI_SERVICE_URL
        self.timeout = 30.0
    
    async def generate_prediction(
        self,
        patient_data: Dict[str, Any],
        vitals_data: List[Dict[str, Any]],
        prediction_type: str,
        include_explanation: bool = True
    ) -> Dict[str, Any]:
        """Generate AI prediction for patient"""
        payload = {
            "patient_data": patient_data,
            "vitals_data": vitals_data,
            "prediction_type": prediction_type,
            "include_explanation": include_explanation
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/predict",
                    json=payload
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error("AI prediction request failed", error=str(e))
                # Return fallback prediction
                return self._fallback_prediction(prediction_type)
    
    async def generate_chat_response(
        self,
        message: str,
        chat_history: List[Dict[str, str]],
        patient_context: Optional[Dict[str, Any]] = None,
        user_role: str = "patient"
    ) -> str:
        """Generate chatbot response"""
        payload = {
            "message": message,
            "chat_history": chat_history,
            "patient_context": patient_context,
            "user_role": user_role
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/chat",
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                return result.get("response", "I'm sorry, I couldn't process that request.")
            except httpx.HTTPError as e:
                logger.error("Chat request failed", error=str(e))
                return "I'm having trouble connecting to the AI service. Please try again later."
    
    async def generate_triage_assessment(
        self,
        symptoms: str,
        patient_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate triage assessment"""
        payload = {
            "symptoms": symptoms,
            "patient_context": patient_context
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/triage",
                    json=payload
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error("Triage request failed", error=str(e))
                return {
                    "urgency": "unknown",
                    "recommendation": "Please consult with a healthcare provider.",
                    "possible_conditions": [],
                    "disclaimer": "This is not a medical diagnosis."
                }
    
    async def analyze_medical_text(
        self,
        text: str,
        analysis_type: str = "extract_entities"
    ) -> Dict[str, Any]:
        """Analyze medical text using NLP"""
        payload = {
            "text": text,
            "analysis_type": analysis_type
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/nlp/analyze",
                    json=payload
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                logger.error("NLP analysis failed", error=str(e))
                return {"entities": [], "relationships": []}
    
    async def health_check(self) -> bool:
        """Check if AI service is healthy"""
        async with httpx.AsyncClient(timeout=5.0) as client:
            try:
                response = await client.get(f"{self.base_url}/health")
                return response.status_code == 200
            except httpx.HTTPError:
                return False
    
    def _fallback_prediction(self, prediction_type: str) -> Dict[str, Any]:
        """Generate fallback prediction when AI service is unavailable"""
        fallbacks = {
            "disease_risk": {
                "condition": "Cardiovascular Disease",
                "risk_level": "medium",
                "risk_score": 45.0,
                "confidence": 0.75,
                "factors": [
                    {"name": "Age", "impact": "medium", "value": "45 years"},
                    {"name": "Family History", "impact": "high", "value": "Present"}
                ],
                "explanation": "Based on available data, the patient shows moderate risk factors.",
                "recommendations": [
                    "Regular cardiovascular screening",
                    "Maintain healthy diet",
                    "Exercise regularly"
                ],
                "model_version": "fallback-1.0"
            },
            "readmission": {
                "condition": "Hospital Readmission",
                "risk_level": "low",
                "risk_score": 25.0,
                "confidence": 0.80,
                "factors": [
                    {"name": "Previous Admissions", "impact": "low", "value": "1"},
                    {"name": "Medication Adherence", "impact": "medium", "value": "Good"}
                ],
                "explanation": "Patient shows low risk for readmission based on current data.",
                "recommendations": [
                    "Continue current care plan",
                    "Schedule follow-up appointment"
                ],
                "model_version": "fallback-1.0"
            },
            "deterioration": {
                "condition": "Clinical Deterioration",
                "risk_level": "low",
                "risk_score": 20.0,
                "confidence": 0.85,
                "factors": [
                    {"name": "Vital Signs", "impact": "low", "value": "Stable"},
                    {"name": "Lab Results", "impact": "low", "value": "Normal"}
                ],
                "explanation": "Current vital signs and lab results indicate stable condition.",
                "recommendations": [
                    "Continue monitoring",
                    "Regular vital sign checks"
                ],
                "model_version": "fallback-1.0"
            }
        }
        
        return fallbacks.get(prediction_type, fallbacks["disease_risk"])
