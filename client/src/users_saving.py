import re
from uuid import uuid4

from flask import session
from flask_login import current_user
from werkzeug.security import generate_password_hash

from database.config import SessionLocal
from database.schema.user_details import UserDetails

GUEST_ID_PATTERN = re.compile(r"guest_[0-9a-f]{32}")

def is_safe_username(username):
    """
    Check that a username is safe in log in.
    """
    return (
        isinstance(username, str)
        and 0 < len(username) <= 50
        and username not in {".", ".."}
        and not any(character in username for character in ("/", "\\", "\0"))
    )

def is_safe_password(password):
    """
    Check that a password is safe in log in.
    """
    return (
        isinstance(password, str)
        and 0 < len(password) <= 50
        and password not in {".", ".."}
        and not any(character in password for character in ("/", "\\", "\0"))
    )



def is_valid_new_username(username):
    """
    Allow new usernames with specific characters and not starting with guest_.
    """
    return (
        isinstance(username, str)
        and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,49}", username) is not None
        and not username.startswith("guest_")
    )


def get_username():
    """
    Returns the current user's username if logged in,
    if the user is not logged in, generates a unique guest ID the first time 
    and stores it in the session, so subsequent requests from same session use the same guest ID
    
    """
    if current_user.is_authenticated:
        return current_user.id
    guest_id = session.get("guest_id")
    if not isinstance(guest_id, str) or not GUEST_ID_PATTERN.fullmatch(guest_id):
        guest_id = f"guest_{uuid4().hex}"
        session["guest_id"] = guest_id
    return guest_id


def save_user(username: str, password: str):
    """
    Save a new user to the database.
    Password is hashed before saving.
    """
    db = SessionLocal()
    try:
        user = UserDetails(username=username, password_hash=generate_password_hash(password))
        db.add(user)
        db.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        db.close()
