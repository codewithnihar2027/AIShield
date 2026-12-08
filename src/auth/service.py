import re

import bcrypt
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from src.database.connection import session_scope
from src.database.models import AuditLog, User

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def register(name: str, email: str, password: str, confirm: str) -> None:
    name, email = name.strip(), email.strip().lower()
    if not name or len(name) > 100:
        raise ValueError("Enter a name of up to 100 characters.")
    if len(email) > 255 or not EMAIL_PATTERN.match(email):
        raise ValueError("Enter a valid email address.")
    if len(password) < 8 or len(password.encode()) > 72:
        raise ValueError("Password must be 8 to 72 characters.")
    if not (re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
        raise ValueError("Password needs at least one letter and one number.")
    if password != confirm:
        raise ValueError("Passwords do not match.")

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    try:
        with session_scope() as db:
            user = User(name=name, email=email, password_hash=hashed)
            db.add(user)
            db.flush()  # assigns user.id
            db.add(AuditLog(user_id=user.id, action="signup"))
    except IntegrityError:
        raise ValueError("This email is already registered.") from None


def authenticate(email: str, password: str) -> dict | None:
    """Return the user's id and name, or None if the login is wrong."""
    with session_scope() as db:
        user = db.scalar(select(User).where(User.email == email.strip().lower()))
        valid = (
            user is not None
            and len(password.encode()) <= 72
            and bcrypt.checkpw(password.encode(), user.password_hash.encode())
        )
        db.add(AuditLog(
            user_id=user.id if user else None,
            action="login_success" if valid else "login_failed",
        ))
        return {"id": user.id, "name": user.name} if valid else None