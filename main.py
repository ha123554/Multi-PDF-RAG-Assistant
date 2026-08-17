
from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException,
    status,
    BackgroundTasks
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
# FastAPI APP
# ==========================================

app = FastAPI(
    title="Atomcamp AI Assistant API",
    description="Backend APIs for Atomcamp AI Assistant",
    version="1.0"
)


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# REQUEST MODEL
# ==========================================

class ChatRequest(BaseModel):
    question: str


# ==========================================
# HOME API
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Atomcamp AI Assistant API is Running"
    }


# ==========================================
# LOGIN API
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
# REGISTER API
# NORMAL USERS ONLY
# ==========================================

@app.post("/register")
async def register(
    username: str = Form(...),
    password: str = Form(...)
):

    # --------------------------------------
    # Clean username
    # --------------------------------------

    username = username.strip()

    # --------------------------------------
    # Validate username
    # --------------------------------------

    if not username:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username is required."
        )

    # --------------------------------------
    # Validate password
    # --------------------------------------

    if not password:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is required."
        )

    # --------------------------------------
    # bcrypt supports maximum 72 bytes
    # --------------------------------------

    if len(password.encode("utf-8")) > 72:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Password is too long. "
                "Please use a password of 72 bytes or fewer."
            )
        )

    # --------------------------------------
    # Create user
    # --------------------------------------

    try:

        user = create_user(
            username,
            password
        )

    except Exception as e:

        print(
            f"ERROR while creating user: "
            f"{type(e).__name__}: {e}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create user."
        )

    # --------------------------------------
    # Username already exists
    # --------------------------------------

    if user is None:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists."
        )

    # --------------------------------------
    # Success
    # --------------------------------------

    return {
        "message": "User registered successfully.",
        "username": user.username,
        "role": user.role
    }


# ==========================================
# UPLOAD API
# ADMIN ONLY
# ==========================================

@app.post("/upload")
def upload_files(

    background_tasks: BackgroundTasks,

    files: Optional[List[UploadFile]] = File(None),

    website_url: str = Form(""),

    current_admin: dict = Depends(
        get_current_admin
    )

):

    # ==========================================
    # Create uploads directory
    # ==========================================

    os.makedirs(
        "uploads",
        exist_ok=True
    )

    pdf_paths = []

    # ==========================================
    # Save uploaded PDFs
    # ==========================================

    if files:

        for file in files:

            # Skip empty files
            if not file.filename:
                continue

            # Only allow PDF
            if not file.filename.lower().endswith(".pdf"):

                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Only PDF files are allowed: "
                        f"{file.filename}"
                    )
                )

            # Create safe filename
            filename = os.path.basename(
                file.filename
            )

            file_path = os.path.join(
                "uploads",
                filename
            )

            try:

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

            except Exception as e:

                print(
                    f"ERROR saving file: "
                    f"{type(e).__name__}: {e}"
                )

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=(
                        f"Failed to save "
                        f"{file.filename}"
                    )
                )

            finally:

                try:
                    file.file.close()

                except Exception:
                    pass

    # ==========================================
    # Website URL
    # ==========================================

    website_urls = []

    if website_url and website_url.strip():

        website_urls.append(
            website_url.strip()
        )

    # ==========================================
    # Validate input
    # ==========================================

    if not pdf_paths and not website_urls:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Please upload at least one PDF "
                "or enter a Website URL."
            )
        )

    # ==========================================
    # Start Knowledge Base Creation
    # in Background
    # ==========================================

    background_tasks.add_task(
        create_knowledge_base,
        pdf_paths,
        website_urls
    )

    # ==========================================
    # Return Immediately
    # ==========================================

    return {
        "status": "processing",
        "message": (
            "Files uploaded successfully. "
            "Knowledge Base creation has started."
        ),
        "uploaded_files": [
            os.path.basename(path)
            for path in pdf_paths
        ],
        "website_urls": website_urls
    }

    # --------------------------------------
    # Create uploads directory
    # --------------------------------------

    os.makedirs(
        "uploads",
        exist_ok=True
    )

    pdf_paths = []

    # --------------------------------------
    # Save uploaded PDFs
    # --------------------------------------

    if files:

        for file in files:

            # Skip empty files
            if not file.filename:
                continue

            # Only allow PDF
            if not file.filename.lower().endswith(".pdf"):

                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Only PDF files are allowed: "
                        f"{file.filename}"
                    )
                )

            file_path = os.path.join(
                "uploads",
                file.filename
            )

            try:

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

            except Exception as e:

                print(
                    f"ERROR saving file: "
                    f"{type(e).__name__}: {e}"
                )

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=(
                        f"Failed to save "
                        f"{file.filename}"
                    )
                )

            finally:

                try:
                    file.file.close()
                except Exception:
                    pass

    # --------------------------------------
    # Website URL
    # --------------------------------------

    website_urls = []

    if website_url and website_url.strip():

        website_urls.append(
            website_url.strip()
        )

    # --------------------------------------
    # Validate input
    # --------------------------------------

    if not pdf_paths and not website_urls:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Please upload at least one PDF "
                "or enter a Website URL."
            )
        )

    # --------------------------------------
    # Create knowledge base
    # --------------------------------------

    try:

        create_knowledge_base(
            pdf_paths=pdf_paths,
            website_urls=website_urls
        )

    except Exception as e:

        print(
            "ERROR while creating knowledge base: "
            f"{type(e).__name__}: {e}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                "Knowledge base creation failed: "
                f"{str(e)}"
            )
        )

    # --------------------------------------
    # Success
    # --------------------------------------

    return {
        "status": "success",
        "message": "Knowledge Base Created Successfully.",
        "uploaded_files": [
            os.path.basename(path)
            for path in pdf_paths
        ],
        "website_urls": website_urls
    }


# ==========================================
# CHAT API
# LOGGED-IN USERS ONLY
# ==========================================

@app.post("/chat")
async def chat(

    request: ChatRequest,

    current_user: dict = Depends(
        get_current_user
    )

):

    # --------------------------------------
    # Validate question
    # --------------------------------------

    if not request.question.strip():

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty."
        )

    # --------------------------------------
    # Ask question
    # --------------------------------------

    try:

        result = ask_question(
            request.question
        )

        return result

    except Exception as e:

        print(
            f"ERROR while answering question: "
            f"{type(e).__name__}: {e}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                "Failed to process your question."
            )
        )
