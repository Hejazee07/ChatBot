from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid
from app.db.session import get_db
from app.db import models
from app.schemas import chat as chat_schemas
from app.utils.gateway import get_current_user_id

router = APIRouter()

@router.get("/api/threads", response_model=list[chat_schemas.ThreadResponse])
def get_threads(user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    threads = db.query(models.Thread).filter(models.Thread.user_id == user_id).order_by(models.Thread.updated_at.desc()).all()
    return [{"thread_id": t.id, "title": t.title, "created_at": t.created_at, "updated_at": t.updated_at} for t in threads]

@router.get("/api/threads/{thread_id}/messages", response_model=list[chat_schemas.MessageResponse])
def get_messages(thread_id: uuid.UUID, user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    # Ownership verification
    thread = db.query(models.Thread).filter(models.Thread.id == thread_id, models.Thread.user_id == user_id).first()
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found or access denied.")
    
    messages = db.query(models.Message).filter(models.Message.thread_id == thread_id).order_by(models.Message.created_at.asc()).all()
    return [{"message_id": m.id, "role": m.role, "content": m.content, "model_used": m.model_used, "created_at": m.created_at} for m in messages]