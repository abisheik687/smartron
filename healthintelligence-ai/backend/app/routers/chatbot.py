"""
HealthIntelligence AI - Chatbot Router
AI-powered medical chatbot for patient support and triage
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import Optional, List
from datetime import datetime
import uuid

from app.database import get_db
from app.models import ChatMessage, Patient, User
from app.schemas import ChatMessageCreate, ChatMessageResponse, ChatSessionResponse
from app.routers.auth import get_current_user, get_current_active_physician
from app.services.ai_service import AIService

router = APIRouter()
ai_service = AIService()


@router.post("/chat")
async def chat(
    data: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send message to AI chatbot and get response"""
    # Generate session ID if not provided
    session_id = data.session_id or str(uuid.uuid4())
    
    # Save user message
    user_message = ChatMessage(
        user_id=current_user.id,
        session_id=session_id,
        role="user",
        content=data.message,
        context={"patient_id": data.patient_id} if data.patient_id else {}
    )
    db.add(user_message)
    await db.commit()
    
    # Get patient context if specified
    patient_context = None
    if data.patient_id:
        result = await db.execute(
            select(Patient).where(Patient.id == data.patient_id)
        )
        patient = result.scalar_one_or_none()
        if patient:
            patient_context = {
                "name": f"{patient.first_name} {patient.last_name}",
                "age": (datetime.now() - patient.date_of_birth).days // 365,
                "gender": patient.gender,
                "conditions": patient.chronic_conditions,
                "medications": patient.medications
            }
    
    # Get chat history for context
    history_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(desc(ChatMessage.created_at))
        .limit(10)
    )
    history = list(reversed(history_result.scalars().all()))
    
    # Generate AI response
    try:
        ai_response_text = await ai_service.generate_chat_response(
            message=data.message,
            chat_history=[{"role": h.role, "content": h.content} for h in history],
            patient_context=patient_context,
            user_role=current_user.role
        )
    except Exception as e:
        ai_response_text = "I apologize, but I'm having trouble processing your request. Please try again or contact support if the issue persists."
    
    # Save AI response
    ai_message = ChatMessage(
        user_id=current_user.id,
        session_id=session_id,
        role="assistant",
        content=ai_response_text,
        context={"patient_id": data.patient_id} if data.patient_id else {}
    )
    db.add(ai_message)
    await db.commit()
    await db.refresh(ai_message)
    
    return {
        "session_id": session_id,
        "response": ai_response_text,
        "message_id": ai_message.id,
        "timestamp": ai_message.created_at.isoformat()
    }


@router.get("/sessions/{session_id}/history")
async def get_chat_history(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get chat history for a session"""
    result = await db.execute(
        select(ChatMessage)
        .where(
            (ChatMessage.session_id == session_id) &
            (ChatMessage.user_id == current_user.id)
        )
        .order_by(ChatMessage.created_at)
    )
    messages = result.scalars().all()
    
    if not messages:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return ChatSessionResponse(
        session_id=session_id,
        messages=[ChatMessageResponse.model_validate(m) for m in messages],
        created_at=messages[0].created_at if messages else datetime.utcnow()
    )


@router.get("/sessions")
async def list_chat_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all chat sessions for user"""
    result = await db.execute(
        select(
            ChatMessage.session_id,
            func.min(ChatMessage.created_at).label("created_at"),
            func.max(ChatMessage.created_at).label("last_message_at")
        )
        .where(ChatMessage.user_id == current_user.id)
        .group_by(ChatMessage.session_id)
        .order_by(desc("last_message_at"))
    )
    sessions = result.all()
    
    return [
        {
            "session_id": s.session_id,
            "created_at": s.created_at.isoformat(),
            "last_message_at": s.last_message_at.isoformat()
        }
        for s in sessions
    ]


@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a chat session"""
    result = await db.execute(
        select(ChatMessage).where(
            (ChatMessage.session_id == session_id) &
            (ChatMessage.user_id == current_user.id)
        )
    )
    messages = result.scalars().all()
    
    if not messages:
        raise HTTPException(status_code=404, detail="Session not found")
    
    for message in messages:
        await db.delete(message)
    
    await db.commit()
    
    return {"success": True, "message": "Session deleted"}


@router.post("/triage")
async def triage_assessment(
    symptoms: str,
    patient_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get AI triage assessment based on symptoms"""
    # Get patient context if available
    patient_context = None
    if patient_id:
        result = await db.execute(
            select(Patient).where(Patient.id == patient_id)
        )
        patient = result.scalar_one_or_none()
        if patient:
            patient_context = {
                "age": (datetime.now() - patient.date_of_birth).days // 365,
                "gender": patient.gender,
                "conditions": patient.chronic_conditions,
                "allergies": patient.allergies
            }
    
    # Generate triage assessment
    try:
        triage_result = await ai_service.generate_triage_assessment(
            symptoms=symptoms,
            patient_context=patient_context
        )
    except Exception as e:
        triage_result = {
            "urgency": "unknown",
            "recommendation": "Please consult with a healthcare provider for proper assessment.",
            "possible_conditions": [],
            "disclaimer": "This is not a medical diagnosis. Please seek professional medical advice."
        }
    
    return triage_result


@router.get("/quick-responses")
async def get_quick_responses(
    current_user: User = Depends(get_current_user)
):
    """Get quick response suggestions for common queries"""
    return {
        "patient_queries": [
            "What are my recent vital signs?",
            "What medications am I currently taking?",
            "When is my next appointment?",
            "What do my test results mean?",
            "How can I improve my health?"
        ],
        "physician_queries": [
            "Show high-risk patients",
            "Summarize patient's medical history",
            "What are the latest guidelines for hypertension?",
            "Drug interactions for this patient",
            "Generate clinical summary"
        ],
        "general_queries": [
            "What services does this platform offer?",
            "How do I use the monitoring features?",
            "Explain the risk prediction system",
            "How is my data protected?",
            "Contact support"
        ]
    }
