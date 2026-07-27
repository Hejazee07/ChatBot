from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime
from uuid import UUID

class ThreadResponse(BaseModel):
    thread_id: UUID
    title: str
    created_at: datetime
    updated_at: datetime

class MessageResponse(BaseModel):
    message_id: UUID
    role: str
    content: str
    model_used: Optional[str] = None
    created_at: datetime

class ChatRequest(BaseModel):
    thread_id: Optional[UUID] = None
    # Strictly enforce our three AI options
    model_choice: Literal["mistral", "gemini", "llama3"]
    user_message: str

class ChatResponse(BaseModel):
    thread_id: UUID
    ai_reply: str
    actual_model_name: str
    notice: Optional[str] = None