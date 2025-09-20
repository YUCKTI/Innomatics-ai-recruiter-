# app/auth_utils.py
import hashlib
import secrets
from datetime import datetime, timedelta
from .database import db

def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return hash_password(plain_password) == hashed_password

def create_session_token() -> str:
    """Create a secure random session token"""
    return secrets.token_urlsafe(32)

def create_user(email: str, password: str, full_name: str, user_type: str):
    """Create a new user"""
    hashed_password = hash_password(password)
    return db.create_user(email, hashed_password, full_name, user_type)

def authenticate_user(email: str, password: str):
    """Authenticate user"""
    user = db.get_user_by_email(email)
    if not user:
        return None
    
    if verify_password(password, user[2]):  # password_hash is at index 2
        return user
    return None

def login_user(user_id: int):
    """Login user and create session"""
    session_token = create_session_token()
    expires_at = (datetime.now() + timedelta(days=7)).isoformat()
    
    db.create_session(session_token, user_id, expires_at)
    return session_token

def get_current_user(session_token: str):
    """Get current user from session token"""
    session = db.get_session(session_token)
    if not session:
        return None
    
    # Check if session is expired
    expires_at = datetime.fromisoformat(session[3])
    if datetime.now() > expires_at:
        db.delete_session(session_token)
        return None
    
    user = db.get_user_by_id(session[1])  # user_id is at index 1
    return user

def logout_user(session_token: str):
    """Logout user by deleting session"""
    db.delete_session(session_token)