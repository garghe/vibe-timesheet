from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests
import os
import secrets
from .. import schemas, models, database, crud
from ..dependencies import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES, get_db

router = APIRouter(tags=["auth"]) # Removed prefix to allow root /callback if needed, or we handle routing carefully

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "your-google-client-id")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "your-google-client-secret")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:8080/callback")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:8501")

# Scopes required for Google login
SCOPES = [
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "openid",
]

@router.get("/auth/login/google")
async def login_google():
    flow = Flow.from_client_config(
        {
            "web": {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true"
    )
    return RedirectResponse(authorization_url)

@router.get("/callback")
async def callback(request: Request, db: Session = Depends(get_db)):
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="Code not found")

    try:
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=SCOPES,
            redirect_uri=REDIRECT_URI
        )
        import logging
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        logger.info(f"DEBUG: client_id={GOOGLE_CLIENT_ID}")
        logger.info(f"DEBUG: redirect_uri={REDIRECT_URI}")
        logger.info(f"DEBUG: client_secret_len={len(GOOGLE_CLIENT_SECRET)}")
        logger.info(f"DEBUG: client_secret_prefix={GOOGLE_CLIENT_SECRET[:5]}")
        flow.fetch_token(code=code)
        credentials = flow.credentials
        
        # Verify the ID token
        id_info = id_token.verify_oauth2_token(
            credentials.id_token,
            requests.Request(),
            GOOGLE_CLIENT_ID,
            clock_skew_in_seconds=10
        )
        
        email = id_info.get("email")
        if not email:
             raise HTTPException(status_code=400, detail="Email not found in token")

    except ValueError as e:
         raise HTTPException(status_code=400, detail=str(e))

    user = crud.get_user_by_email(db, email=email)
    
    # Bootstrap: If no users exist, create the first one as Admin
    if not user:
        user_count = db.query(models.User).count()
        if user_count == 0:
            user = models.User(email=email, is_admin=True, max_working_hours=8)
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
             # For simpler onboarding in this POC, we could auto-create regular users
             # But requirement said "Admin creates ...". 
             # Let's reject if not found, OR allow simple signup?
             # User Management (Admin Only) -> Interface to create "Regular" and "Admin" users.
             # This implies regular users cannot sign up themselves.
             # We will redirect to frontend with error or just fail.
             # Better: Redirect with error param.
             return RedirectResponse(url=f"{FRONTEND_URL}/?error=UserNotFound")

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    # Redirect back to frontend with the token
    return RedirectResponse(url=f"{FRONTEND_URL}/?token={access_token}")
