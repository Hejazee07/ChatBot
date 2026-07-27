from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db import models
from app.schemas import auth as auth_schemas
from app.utils import security

router = APIRouter()

@router.post("/api/auth/signup", response_model=auth_schemas.SignupResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: auth_schemas.UserAuth, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="An account with this email address already exists.")
    
    new_user = models.User(email=payload.email, hashed_password=security.hash_password(payload.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {"user_id": new_user.id, "email": new_user.email, "message": "User account created successfully."}

@router.post("/api/auth/login", response_model=auth_schemas.TokenResponse)
def login(payload: auth_schemas.UserAuth, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not security.verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    
    token = security.create_access_token(user_id=user.id)
    return {"access_token": token, "token_type": "bearer"}