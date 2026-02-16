"""
HealthIntelligence AI - AI Microservice
Handles AI/ML predictions, NLP, and model inference
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
from contextlib import asynccontextmanager
import structlog
import os

from models.predictor import HealthPredictor
from models.chatbot import MedicalChatbot
from models.nlp import MedicalNLP

logger = structlog.get_logger()

# Global model instances
health_predictor: HealthPredictor = None
medical_chatbot: MedicalChatbot = None
medical_nlp: MedicalNLP = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global health_predictor, medical_chatbot, medical_nlp
    
    # Startup - load models
    logger.info("Loading AI models...")
    
    health_predictor = HealthPredictor()
    await health_predictor.load()
    
    medical_chatbot = MedicalChatbot()
    await medical_chatbot.load()
    
    medical_nlp = MedicalNLP()
    await medical_nlp.load()
    
    logger.info("AI models loaded successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down AI service")


app = FastAPI(
    title="HealthIntelligence AI Service",
    description="AI/ML microservice for healthcare predictions and NLP",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== Request/Response Models ==============

class PredictionRequest(BaseModel):
    patient_data: Dict[str, Any]
    vitals_data: List[Dict[str, Any]]
    prediction_type: str  # disease_risk, readmission, deterioration
    include_explanation: bool = True


class PredictionResponse(BaseModel):
    condition: str
    risk_level: str
    risk_score: float
    confidence: float
    factors: List[Dict[str, Any]]
    explanation: Optional[str] = None
    recommendations: List[str]
    model_version: str


class ChatRequest(BaseModel):
    message: str
    chat_history: List[Dict[str, str]]
    patient_context: Optional[Dict[str, Any]] = None
    user_role: str = "patient"


class ChatResponse(BaseModel):
    response: str


class TriageRequest(BaseModel):
    symptoms: str
    patient_context: Optional[Dict[str, Any]] = None


class TriageResponse(BaseModel):
    urgency: str
    recommendation: str
    possible_conditions: List[str]
    disclaimer: str


class NLPRequest(BaseModel):
    text: str
    analysis_type: str = "extract_entities"


class NLPResponse(BaseModel):
    entities: List[Dict[str, Any]]
    relationships: List[Dict[str, Any]]


# ============== Endpoints ==============

@app.get("/")
async def root():
    return {
        "service": "HealthIntelligence AI Service",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    models_loaded = all([
        health_predictor is not None,
        medical_chatbot is not None,
        medical_nlp is not None
    ])
    
    return {
        "status": "healthy" if models_loaded else "loading",
        "models_loaded": models_loaded
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """Generate health prediction"""
    try:
        result = await health_predictor.predict(
            patient_data=request.patient_data,
            vitals_data=request.vitals_data,
            prediction_type=request.prediction_type,
            include_explanation=request.include_explanation
        )
        return result
    except Exception as e:
        logger.error("Prediction failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Generate chatbot response"""
    try:
        response = await medical_chatbot.generate_response(
            message=request.message,
            chat_history=request.chat_history,
            patient_context=request.patient_context,
            user_role=request.user_role
        )
        return ChatResponse(response=response)
    except Exception as e:
        logger.error("Chat generation failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Chat generation failed: {str(e)}")


@app.post("/triage", response_model=TriageResponse)
async def triage(request: TriageRequest):
    """Generate triage assessment"""
    try:
        result = await medical_chatbot.triage_assessment(
            symptoms=request.symptoms,
            patient_context=request.patient_context
        )
        return TriageResponse(**result)
    except Exception as e:
        logger.error("Triage failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Triage failed: {str(e)}")


@app.post("/nlp/analyze", response_model=NLPResponse)
async def analyze_text(request: NLPRequest):
    """Analyze medical text"""
    try:
        result = await medical_nlp.analyze(
            text=request.text,
            analysis_type=request.analysis_type
        )
        return NLPResponse(**result)
    except Exception as e:
        logger.error("NLP analysis failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"NLP analysis failed: {str(e)}")


@app.get("/models/info")
async def get_models_info():
    """Get information about loaded models"""
    return {
        "predictor": {
            "name": "HealthPredictor",
            "version": "1.0.0",
            "types": ["disease_risk", "readmission", "deterioration"],
            "accuracy": 0.94
        },
        "chatbot": {
            "name": "MedicalChatbot",
            "version": "1.0.0",
            "model": "llama2-7b-medical",
            "capabilities": ["conversation", "triage", "summarization"]
        },
        "nlp": {
            "name": "MedicalNLP",
            "version": "1.0.0",
            "capabilities": ["entity_extraction", "relation_extraction", "sentiment_analysis"]
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8001")),
        reload=os.getenv("DEBUG", "false").lower() == "true"
    )
