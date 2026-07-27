import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from app.db.session import get_db
from app.db import models
from app.schemas import chat as chat_schemas
from app.utils.gateway import get_current_user_id
from app.services import llm_router

router = APIRouter()

@router.post("/api/chat", response_model=chat_schemas.ChatResponse)
async def chat_engine(
    payload: chat_schemas.ChatRequest, 
    user_id: str = Depends(get_current_user_id), 
    db: Session = Depends(get_db)
):
    
    # 1. Thread normalization (Strategy A or B)
    active_thread_id = payload.thread_id
    if active_thread_id:
        thread = db.query(models.Thread).filter(
            models.Thread.id == active_thread_id, 
            models.Thread.user_id == user_id
        ).first()
        
        if not thread:
            new_thread = models.Thread(
                id=active_thread_id, 
                user_id=user_id, 
                title=payload.user_message[:40]
            )
            db.add(new_thread)
    else:
        active_thread_id = uuid.uuid4()
        new_thread = models.Thread(
            id=active_thread_id, 
            user_id=user_id, 
            title=payload.user_message[:40]
        )
        db.add(new_thread)
    db.commit()

    # 2. Database insertion (User turn)
    user_msg = models.Message(
        thread_id=active_thread_id, 
        role="user", 
        content=payload.user_message
    )
    db.add(user_msg)
    db.commit()

    # 3. Context window extraction
    recent_messages = db.query(models.Message)\
        .filter(models.Message.thread_id == active_thread_id)\
        .order_by(models.Message.created_at.desc())\
        .limit(6)\
        .all()
    context_payload = [{"role": m.role, "content": m.content} for m in reversed(recent_messages)]

    # 4. Waterfall fallback engine (Delegated to service layer)
    # Using 'await' because the service returns a coroutine 
    llm_response = await llm_router.process_waterfall_llm(
        model_choice=payload.model_choice, 
        context=context_payload
    )

    # 5. Database insertion (AI turn)
    # In your chat_engine function
    ai_msg = models.Message(
        thread_id=active_thread_id,
        role="assistant",
        content=llm_response["ai_reply"],
        model_used=llm_response.get("actual_model_name", "unknown") # Fallback to "unknown"
    )
    db.add(ai_msg)
    
    # Update thread's updated_at timestamp
    db.query(models.Thread).filter(models.Thread.id == active_thread_id).update({"updated_at": func.now()})
    db.commit()

    # 6. Payload dispatch
    return {
        "thread_id": active_thread_id,
        "ai_reply": llm_response["ai_reply"],
        "actual_model_name": llm_response["actual_model_name"],
        "notice": llm_response["notice"]
    }