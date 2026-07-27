from pydantic import BaseModel, EmailStr
from uuid import UUID

class UserAuth(BaseModel):
    email: EmailStr
    password: str

class SignupResponse(BaseModel):
    user_id: UUID
    email: str
    message: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str