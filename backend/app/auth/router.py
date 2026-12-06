from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.google import GoogleSignInError, verify_google_credential
from app.auth.models import DEFAULT_EMAIL_SETTINGS, User
from app.auth.schemas import (
    AuthResponse,
    DeleteAccountRequest,
    GoogleLoginRequest,
    LoginRequest,
    PasswordChange,
    PreferencesUpdate,
    ProfileUpdate,
    SignupRequest,
    UserOut,
    UsernameCheck,
)
from app.auth.security import create_access_token, hash_password, verify_password
from app.auth.service import apply_profile, check_username, find_user_by_email, make_username
from app.core.database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])

PROFILE_FIELDS = {"contact_email", "phone", "state", "city", "goal", "experience", "wants_emails"}


def build_auth_response(user, is_new_user=False):
    return AuthResponse(
        access_token=create_access_token(user.id),
        is_new_user=is_new_user,
        user=UserOut.model_validate(user),
    )


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    email = request.email.lower()
    if find_user_by_email(db, email):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists.")
    user = User(
        email=email,
        password_hash=hash_password(request.password),
        full_name=request.full_name.strip(),
        username=make_username(db, email),
        contact_email=email,
        email_settings=dict(DEFAULT_EMAIL_SETTINGS),
    )
    apply_profile(user, request.model_dump(include=PROFILE_FIELDS))
    db.add(user)
    db.commit()
    db.refresh(user)
    return build_auth_response(user, is_new_user=True)


@router.post("/login", response_model=AuthResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = find_user_by_email(db, request.email)
    if user is None or not verify_password(request.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password.")
    return build_auth_response(user)


@router.post("/google", response_model=AuthResponse)
def google_login(request: GoogleLoginRequest, db: Session = Depends(get_db)):
    try:
        info = verify_google_credential(request.credential)
    except GoogleSignInError as error:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(error)) from error

    user = db.query(User).filter(User.google_id == info["google_id"]).first() or find_user_by_email(db, info["email"])
    is_new_user = user is None
    if is_new_user:
        user = User(
            email=info["email"],
            full_name=info["full_name"] or info["email"].split("@")[0],
            username=make_username(db, info["email"]),
            contact_email=info["email"],
            email_settings=dict(DEFAULT_EMAIL_SETTINGS),
        )
        db.add(user)
    user.google_id = info["google_id"]
    db.commit()
    db.refresh(user)
    return build_auth_response(user, is_new_user=is_new_user)


@router.get("/username-available", response_model=UsernameCheck)
def username_available(
    username: str = Query(min_length=1, max_length=40),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    available, message = check_username(db, username, user.id)
    if username.strip().lower() == user.username:
        return UsernameCheck(available=True, message="Looks good.")
    return UsernameCheck(available=available, message=message)


@router.get("/me", response_model=UserOut)
def read_me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_me(request: ProfileUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    changes = request.model_dump(exclude_unset=True)
    if changes.get("username"):
        available, message = check_username(db, changes["username"], user.id)
        if not available:
            raise HTTPException(status.HTTP_409_CONFLICT, message)
        changes["username"] = changes["username"].strip().lower()
    apply_profile(user, changes)
    db.commit()
    db.refresh(user)
    return user


@router.put("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(request: PasswordChange, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.has_password and not verify_password(request.current_password or "", user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Your current password is not correct.")
    user.password_hash = hash_password(request.new_password)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/me/preferences", response_model=UserOut)
def update_preferences(
    request: PreferencesUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    user.default_purpose = request.default_purpose
    user.default_down_payment = request.default_down_payment
    user.default_loan_years = request.default_loan_years
    user.email_settings = dict(request.email_settings)
    db.commit()
    db.refresh(user)
    return user


@router.get("/me/export")
def export_me(user: User = Depends(get_current_user)):
    return {"account": UserOut.model_validate(user).model_dump(by_alias=True, mode="json")}


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_me(request: DeleteAccountRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    db.delete(user)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
