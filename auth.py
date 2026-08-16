from datetime import datetime, timedelta, timezone
from typing import Optional
import os

from dotenv import load_dotenv
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session
from database import SessionLocal
from models import User


# ==========================================
# Load Environment Variables
# ==========================================

load_dotenv()


# ==========================================
# JWT Settings
# ==========================================

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY is not set in the .env file."
    )

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 60


# ==========================================
# Password Hashing
# ==========================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


# ==========================================
# OAuth2
# ==========================================

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/login"
)


# ==========================================
# Password Verification
# ==========================================

def verify_password(
    plain_password: str,
    hashed_password: str
):

    return pwd_context.verify(
        plain_password,
        hashed_password
    )


# ==========================================
# Authenticate User
# ==========================================

def authenticate_user(
    username: str,
    password: str
):

    db: Session = SessionLocal()

    try:

        user = db.query(User).filter(
            User.username == username
        ).first()

        if not user:
            return None

        if not verify_password(
            password,
            user.password
        ):
            return None

        return user

    finally:

        db.close()


# ==========================================
# Create New User
# ==========================================

def create_user(
    username: str,
    password: str
):

    db: Session = SessionLocal()

    try:

        # Check if username already exists

        existing_user = db.query(User).filter(
            User.username == username
        ).first()

        if existing_user:
            return None

        # Create normal user

        new_user = User(
            username=username,
            password=pwd_context.hash(password),
            role="user"
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    finally:

        db.close()


# ==========================================
# Create JWT Token
# ==========================================

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
):

    to_encode = data.copy()

    if expires_delta:

        expire = (
            datetime.now(timezone.utc)
            + expires_delta
        )

    else:

        expire = (
            datetime.now(timezone.utc)
            + timedelta(minutes=15)
        )

    to_encode.update(
        {
            "exp": expire
        }
    )

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt


# ==========================================
# Get Current User
# ==========================================

async def get_current_user(
    token: str = Depends(oauth2_scheme)
):

    credentials_exception = HTTPException(

        status_code=status.HTTP_401_UNAUTHORIZED,

        detail="Could not validate credentials",

        headers={
            "WWW-Authenticate": "Bearer"
        }

    )

    # --------------------------------------
    # Decode JWT
    # --------------------------------------

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise credentials_exception

    except JWTError:

        raise credentials_exception

    # --------------------------------------
    # Get User From SQLite
    # --------------------------------------

    db: Session = SessionLocal()

    try:

        user = db.query(User).filter(
            User.username == username
        ).first()

        if user is None:
            raise credentials_exception

        return {
            "username": user.username,
             "role": user.role
        }

    finally:

        db.close()


# ==========================================
# Admin Authorization
# ==========================================

async def get_current_admin(
    current_user: dict = Depends(get_current_user)
):

    if current_user["role"] != "admin":

        raise HTTPException(

            status_code=status.HTTP_403_FORBIDDEN,

            detail="Admin access required"

        )

    return current_user