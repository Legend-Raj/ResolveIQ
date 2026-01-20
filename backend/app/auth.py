"""
Authentication and Authorization Module

Handles user authentication, JWT token generation, and password hashing.
Implements role-based access control (RBAC) for employees, agents, and admins.

Security Note: This implementation uses SHA-256 for simplicity in an academic context.
Production systems should use bcrypt or argon2 for password hashing.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import BaseModel
from sqlmodel import Session, select

from .config import settings
from .database import get_session
from .models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/login")


class Token(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str
    role: str
    username: str


class TokenData(BaseModel):
    """Token payload data"""
    username: Optional[str] = None


class LoginRequest(BaseModel):
    """Login credentials"""
    username: str
    password: str


def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return hash_password(plain_password) == hashed_password


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def get_user(session: Session, username: str) -> Optional[User]:
    """Retrieve user from database"""
    return session.get(User, username)


def authenticate_user(session: Session, username: str, password: str) -> Optional[User]:
    """Authenticate user with username and password"""
    user = get_user(session, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session)
) -> User:
    """Get current authenticated user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = get_user(session, username)
    if user is None:
        raise credentials_exception
    
    return user


def require_agent(current_user: User = Depends(get_current_user)) -> User:
    """Require agent or admin role"""
    if current_user.role not in ("agent", "admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Agent or admin access required"
        )
    return current_user


def seed_default_users(session: Session):
    """Seed database with default users for development/testing"""
    default_users = [
        User(
            username="employee_1",
            hashed_password=hash_password("password"),
            role="employee",
            full_name="Alice Johnson",
        ),
        User(
            username="employee_2",
            hashed_password=hash_password("password"),
            role="employee",
            full_name="Bob Smith",
        ),
        User(
            username="agent_john",
            hashed_password=hash_password("password"),
            role="agent",
            full_name="John Doe",
            domain="General",
        ),
        User(
            username="agent_it",
            hashed_password=hash_password("password"),
            role="agent",
            full_name="Sarah Tech",
            domain="IT",
        ),
        User(
            username="agent_network",
            hashed_password=hash_password("password"),
            role="agent",
            full_name="Mike Network",
            domain="Network",
        ),
        User(
            username="agent_hardware",
            hashed_password=hash_password("password"),
            role="agent",
            full_name="Emma Hardware",
            domain="Hardware",
        ),
        User(
            username="agent_software",
            hashed_password=hash_password("password"),
            role="agent",
            full_name="Chris Software",
            domain="Software",
        ),
    ]
    
    for user_data in default_users:
        existing = session.get(User, user_data.username)
        if not existing:
            session.add(user_data)
    
    session.commit()

