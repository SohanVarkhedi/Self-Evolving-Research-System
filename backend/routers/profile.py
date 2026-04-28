"""
EvoResearch Profile Router
/user-profile — User profile management.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db, User, Interaction
from auth import get_current_user, hash_password
from models.schemas import (
    UserProfileResponse, UpdateProfileRequest,
    RegisterRequest, LoginResponse,
)
from services.personalization import get_user_profile, infer_user_level

router = APIRouter(tags=["Profile"])


@router.get("/user-profile", response_model=UserProfileResponse)
async def user_profile(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the current user's profile with computed fields."""
    profile = get_user_profile(user, db)

    total = (
        db.query(func.count(Interaction.id))
        .filter(Interaction.user_id == user.id)
        .scalar()
        or 0
    )

    return UserProfileResponse(
        user_id=user.id,
        username=user.username,
        user_level=profile["user_level"],
        preferences=profile["preferences"],
        topic_weights=profile["topic_weights"],
        total_interactions=total,
        member_since=user.created_at.isoformat() if user.created_at else "",
    )


@router.put("/user-profile")
async def update_profile(
    req: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user preferences and level."""
    if req.user_level:
        user.user_level = req.user_level
    if req.preferences:
        prefs = user.preferences or {}
        prefs.update(req.preferences)
        user.preferences = prefs

    db.commit()

    return {"status": "updated", "user_id": user.id}


@router.post("/register", response_model=LoginResponse)
async def register(req: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user."""
    existing = db.query(User).filter(User.username == req.username).first()
    if existing:
        return LoginResponse(status="error: username already exists", user_id="", username="")

    user = User(
        username=req.username,
        password_hash=hash_password(req.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return LoginResponse(status="ok", user_id=user.id, username=user.username)


@router.post("/login", response_model=LoginResponse)
async def login(req: RegisterRequest, db: Session = Depends(get_db)):
    """Login and verify credentials."""
    from auth import verify_password

    user = db.query(User).filter(User.username == req.username).first()
    if not user or not verify_password(req.password, user.password_hash):
        return LoginResponse(status="error: invalid credentials", user_id="", username="")

    # Auto-infer user level on login
    inferred_level = infer_user_level(user, db)
    if inferred_level != user.user_level:
        user.user_level = inferred_level
        db.commit()

    return LoginResponse(status="ok", user_id=user.id, username=user.username)
