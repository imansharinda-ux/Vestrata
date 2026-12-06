import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import User

RESERVED_USERNAMES = {"admin", "vestrata", "support", "api", "root"}
USERNAME_PATTERN = re.compile(r"^[a-z0-9_.]{3,30}$")


def find_user_by_email(db: Session, email):
    return db.scalar(select(User).where(User.email == email.lower()))


def is_username_taken(db: Session, username, user_id=None):
    if username in RESERVED_USERNAMES:
        return True
    query = select(User.id).where(User.username == username)
    if user_id is not None:
        query = query.where(User.id != user_id)
    return db.scalar(query) is not None


def check_username(db: Session, username, user_id=None):
    value = username.strip().lower()
    if not USERNAME_PATTERN.match(value):
        return False, "Use 3 to 30 letters, numbers, . or _."
    if is_username_taken(db, value, user_id):
        return False, f"@{value} is taken."
    return True, f"@{value} is available."


def make_username(db: Session, email):
    base = re.sub(r"[^a-z0-9_.]", "", email.split("@")[0].lower())[:24] or "user"
    if len(base) < 3:
        base = (base + "user")[:24]
    username = base
    number = 1
    while is_username_taken(db, username):
        number += 1
        username = f"{base}{number}"
    return username


def apply_profile(user: User, fields: dict):
    for key, value in fields.items():
        if value is not None:
            setattr(user, key, value.strip() if isinstance(value, str) else value)
