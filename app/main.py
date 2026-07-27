from fastapi import FastAPI
from dotenv import load_dotenv

# Load the environment variables from .env first
from fastapi.middleware.cors import CORSMiddleware


from app.api import auth, threads, chat
from app.db.session import engine
from app.db import models

load_dotenv()

app = FastAPI(title="Multi-Model AI Chatbot")
# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, OPTIONS, etc.)
    allow_headers=["*"],  # Allows all headers
)


# Register the modular APIRouters
app.include_router(auth.router, tags=["Auth"])
app.include_router(threads.router, tags=["Threads"])
app.include_router(chat.router, tags=["Chat"])

# In a production environment, disable create_all and rely on Alembic
models.Base.metadata.create_all(bind=engine)