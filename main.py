from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException,
    status
)

from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List, Optional
from datetime import timedelta

import os
import shutil

from src.data_ingestion import create_knowledge_base
from src.chat_api import ask_question

from database import Base, engine

from auth import (
    authenticate_user,
    create_user,
    create_access_token,
    get_current_user,
    get_current_admin,
    ACCESS_TOKEN_EXPIRE_MINUTES
)


# ==========================================
# FastAPI App
# ==========================================

app = FastAPI(
    title="Atomcamp AI Assistant API",
    description="Backend APIs for Atomcamp AI Assistant",
    version="1.0"
)


# ==========================================
# Create Database Tables
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# Request Model
# ==========================================

class ChatRequest(BaseModel):
    question: str


# ==========================================
# Home API
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Atomcamp AI Assistant API is Running"
    }


# ==========================================
# Login API
# ==========================================

@app.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):

    user = authenticate_user(
        form_data.username,
        form_data.password
    )

    if not user:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    access_token_expires = timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    access_token = create_access_token(
        data={
            "sub": user.username,
            "role": user.role
        },
        expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }


# ==========================================
# Register API
# Normal Users Only
# ==========================================

@app.post("/register")
async def register(
    username: str = Form(...),
    password: str = Form(...)
):

    username = username.strip()

    # --------------------------------------
    # Validation
    # --------------------------------------

    if not username:

        raise HTTPException(
            status_code=400,
            detail="Username is required."
        )

    if not password:

        raise HTTPException(
            status_code=400,
            detail="Password is required."
        )

    # --------------------------------------
    # Create Normal User
    # --------------------------------------

    user = create_user(
        username,
        password
    )

    # --------------------------------------
    # Username Already Exists
    # --------------------------------------

    if user is None:

        raise HTTPException(
            status_code=400,
            detail="Username already exists."
        )

    return {
        "message": "User registered successfully.",
        "username": user.username,
        "role": user.role
    }


# ==========================================
# Upload API
# ADMIN ONLY
# ==========================================

@app.post("/upload")
async def upload_files(

    files: Optional[List[UploadFile]] = File(None),

    website_url: str = Form(""),

    current_admin: dict = Depends(
        get_current_admin
    )

):

    os.makedirs(
        "uploads",
        exist_ok=True
    )

    pdf_paths = []

    # --------------------------------------
    # Save PDFs
    # --------------------------------------

    if files:

        for file in files:

            file_path = os.path.join(
                "uploads",
                file.filename
            )

            with open(
                file_path,
                "wb"
            ) as buffer:

                shutil.copyfileobj(
                    file.file,
                    buffer
                )

            pdf_paths.append(
                file_path
            )

    # --------------------------------------
    # Website URL
    # --------------------------------------

    website_urls = []

    if website_url.strip():

        website_urls.append(
            website_url.strip()
        )

    # --------------------------------------
    # Validation
    # --------------------------------------

    if not pdf_paths and not website_urls:

        return {
            "status": "error",
            "message":
                "Please upload at least one PDF or enter a Website URL."
        }

    # --------------------------------------
    # Create Knowledge Base
    # --------------------------------------

    create_knowledge_base(
        pdf_paths=pdf_paths,
        website_urls=website_urls
    )

    return {

        "status": "success",

        "message":
            "Knowledge Base Created Successfully.",

        "uploaded_files": [

            os.path.basename(path)

            for path in pdf_paths
        ],

        "website_urls": website_urls
    }


# ==========================================
# Chat API
# Logged-in Users Only
# ==========================================

@app.post("/chat")
async def chat(

    request: ChatRequest,

    current_user: dict = Depends(
        get_current_user
    )

):

    result = ask_question(
        request.question
    )

    return result