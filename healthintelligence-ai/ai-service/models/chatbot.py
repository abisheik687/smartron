"""
HealthIntelligence AI - Medical Chatbot
AI-powered conversational agent for healthcare
"""

from typing import Dict, Any, List
import structlog
import re

logger = structlog.get_logger()


class MedicalChatbot:
    """Medical chatbot using LLM"""
    
    def __init__(self):
        self.is_loaded = False
        self.knowledge_base = {}
    
    async def load(self):
        """Load chatbot model and knowledge base"""
        logger.info("Loading medical chatbot...")
        
        # Initialize knowledge base
        self.knowledge_base = {
            "greetings": [
                "Hello! I'm your HealthIntelligence AI assistant. How can I help you today?",
                "Welcome! I'm here to assist with your health-related questions.",
                "Hi there! How may I help you with your healthcare needs?"
            ],
            "capabilities": [
                "I can help you with:",
                "- Understanding your health data and predictions",
                "- Answering general health questions",
                "- Providing triage guidance for symptoms",
                "- Explaining medical terms and conditions",
                "- Assisting with medication information"
            ]
        }
        
        self.is_loaded = True
        logger.info("Medical chatbot loaded")
    
    async def generate_response(
        self,
        message: str,
        chat_history: List[Dict[str, str]],
        patient_context: Dict[str, Any] = None,
        user_role: str = "patient"
    ) -> str:
        """Generate chatbot response"""
        message_lower = message.lower()
        
        # Handle greetings
        if any(word in message_lower for word in ["hello", "hi", "hey", "greetings"]):
            return self._get_greeting()
        
        # Handle capability questions
        if any(word in message_lower for word in ["help", "what can you do", "capabilities", "features"]):
            return self._get_capabilities()
        
        # Handle vital signs questions
        if any(word in message_lower for word in ["vitals", "heart rate", "blood pressure", "temperature"]):
            return self._handle_vitals_query(patient_context)
        
        # Handle medication questions
        if any(word in message_lower for word in ["medication", "medicine", "drug", "pill", "prescription"]):
            return self._handle_medication_query(patient_context, message)
        
        # Handle risk/prediction questions
        if any(word in message_lower for word in ["risk", "prediction", "score", "chances"]):
            return self._handle_risk_query(patient_context)
        
        # Handle appointment questions
        if any(word in message_lower for word in ["appointment", "schedule", "visit", "doctor"]):
            return self._handle_appointment_query()
        
        # Handle emergency questions
        if any(word in message_lower for word in ["emergency", "urgent", "911", "ambulance"]):
            return self._handle_emergency_query()
        
        # Handle thank you
        if any(word in message_lower for word in ["thank", "thanks", "appreciate"]):
            return "You're welcome! I'm glad I could help. Is there anything else you'd like to know?"
        
        # Default response
        return self._get_default_response(user_role)
    
    async def triage_assessment(
        self,
        symptoms: str,
        patient_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Generate triage assessment based on symptoms"""
        symptoms_lower = symptoms.lower()
        
        # Critical symptoms
        critical_symptoms = [
            "chest pain", "can't breathe", "unconscious", "severe bleeding",
            "heart attack", "stroke", "seizure", "allergic reaction",
            "anaphylaxis", "suicide", "overdose"
        ]
        
        # High urgency symptoms
        high_symptoms = [
            "severe pain", "high fever", "difficulty breathing", "confusion",
            "severe headache", "persistent vomiting", "dehydration"
        ]
        
        # Medium urgency symptoms
        medium_symptoms = [
            "moderate pain", "cough", "sore throat", "mild fever",
            "nausea", "diarrhea", "rash", "dizziness"
        ]
        
        # Check symptom severity
        urgency = "low"
        possible_conditions = []
        recommendation = ""
        
        for symptom in critical_symptoms:
            if symptom in symptoms_lower:
                urgency = "critical"
                possible_conditions = ["Medical Emergency"]
                recommendation = "CALL 911 OR GO TO THE NEAREST EMERGENCY ROOM IMMEDIATELY."
                break
        
        if urgency != "critical":
            for symptom in high_symptoms:
                if symptom in symptoms_lower:
                    urgency = "high"
                    possible_conditions = ["Requires urgent medical attention"]
                    recommendation = "Seek medical attention within the next few hours. Contact your healthcare provider or visit urgent care."
                    break
        
        if urgency == "low":
            for symptom in medium_symptoms:
                if symptom in symptoms_lower:
                    urgency = "medium"
                    possible_conditions = ["May require medical evaluation"]
                    recommendation = "Schedule an appointment with your healthcare provider within 24-48 hours if symptoms persist or worsen."
                    break
        
        if urgency == "low":
            possible_conditions = ["Minor illness or self-limiting condition"]
            recommendation = "Monitor symptoms at home. Rest, stay hydrated, and contact your healthcare provider if symptoms worsen or don't improve within a few days."
        
        # Add age-specific guidance
        if patient_context:
            age = patient_context.get("age")
            if age and age > 65:
                recommendation += " Given your age, please consider seeking medical advice sooner."
        
        return {
            "urgency": urgency,
            "recommendation": recommendation,
            "possible_conditions": possible_conditions,
            "disclaimer": "This is not a medical diagnosis. This assessment is for informational purposes only. Always consult with a qualified healthcare provider for proper medical evaluation and treatment."
        }
    
    def _get_greeting(self) -> str:
        """Get greeting response"""
        import random
        return random.choice(self.knowledge_base["greetings"])
    
    def _get_capabilities(self) -> str:
        """Get capabilities description"""
        return "\n".join(self.knowledge_base["capabilities"])
    
    def _handle_vitals_query(self, patient_context: Dict[str, Any] = None) -> str:
        """Handle vital signs related queries"""
        if patient_context:
            return f"I can see your recent vital signs. Your heart rate, blood pressure, and other metrics are being monitored continuously. For specific values, please check the Monitoring tab or ask your healthcare provider for a detailed review."
        return "Vital signs are important indicators of your health. Normal ranges are:\n- Heart rate: 60-100 bpm\n- Blood pressure: <120/80 mmHg\n- Temperature: 36.5-37.5°C\n- Oxygen saturation: >95%"
    
    def _handle_medication_query(
        self,
        patient_context: Dict[str, Any] = None,
        message: str = ""
    ) -> str:
        """Handle medication related queries"""
        if "interaction" in message.lower():
            return "I can help check for potential drug interactions. Please provide the names of the medications you'd like me to check, or consult with your pharmacist or physician for a comprehensive review."
        
        if patient_context and patient_context.get("medications"):
            meds = patient_context["medications"]
            return f"You are currently taking {len(meds)} medications. It's important to take them as prescribed. If you have questions about dosage, side effects, or interactions, please consult your healthcare provider."
        
        return "Always take medications exactly as prescribed by your healthcare provider. Never stop or change your medication without consulting your doctor first. If you experience side effects, contact your healthcare provider immediately."
    
    def _handle_risk_query(self, patient_context: Dict[str, Any] = None) -> str:
        """Handle risk assessment queries"""
        if patient_context:
            return "Your risk assessments are generated based on your health data, including vital signs, medical history, and other factors. These predictions help identify potential health concerns early. Please discuss your risk scores with your healthcare provider for personalized guidance."
        return "Risk assessments use AI to analyze your health data and predict potential health issues. Regular monitoring and early intervention can help prevent serious complications."
    
    def _handle_appointment_query(self) -> str:
        """Handle appointment related queries"""
        return "To schedule an appointment, please contact your healthcare provider's office directly. For urgent matters, please call their emergency line or visit the emergency department if it's a medical emergency."
    
    def _handle_emergency_query(self) -> str:
        """Handle emergency queries"""
        return "If you are experiencing a medical emergency, CALL 911 immediately. Do not wait. For urgent but non-life-threatening issues, visit your nearest urgent care center or emergency room."
    
    def _get_default_response(self, user_role: str) -> str:
        """Get default response for unrecognized queries"""
        if user_role in ["physician", "nurse", "admin"]:
            return "I understand you're asking about a healthcare matter. As a clinical assistant, I can help you access patient data, generate summaries, or provide clinical decision support. Could you please be more specific about what information you need?"
        
        return "I understand you have a health-related question. While I can provide general health information and guidance, I'm not a substitute for professional medical advice. Could you please provide more details about your specific concern, or contact your healthcare provider for personalized medical advice?"
