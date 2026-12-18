
import os
import sqlite3

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database.db import (
    create_user,
    get_user_by_email
)


# ==========================================
# 1. REGISTER A CITIZEN
# ==========================================

def register_citizen(name, email, password):

    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."

    if len(name) > 100:
        return False, "Name must not exceed 100 characters."

    if len(email) > 254:
        return False, "Email address is too long."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash = generate_password_hash(password)

    try:
        create_user(
            name=name,
            email=email,
            password_hash=password_hash,
            role="citizen"
        )

        return True, "Registration successful!"

    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."


# ==========================================
# 2. AUTHENTICATE USER LOGIN
# ==========================================

def authenticate_user(email, password, expected_role):

    email = email.strip().lower()

    if not email or not password:
        return None, "Email and password are required."

    if expected_role not in ["citizen", "manager"]:
        return None, "Invalid account type."

    user = get_user_by_email(email)

    if not user:
        return None, "Invalid email or password."

    if user["role"] != expected_role:
        return None, "Invalid email or password."

    if not check_password_hash(
        user["password_hash"],
        password
    ):
        return None, "Invalid email or password."

    return user, "Login successful!"


# ==========================================
# 3. CREATE MANAGER ACCOUNT
# ==========================================

def create_manager_account(name, email, password):

    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."

    if len(name) > 100:
        return False, "Name must not exceed 100 characters."

    if len(email) > 254:
        return False, "Email address is too long."

    if len(password) < 12:
        return False, "Manager password must contain at least 12 characters."

    if get_user_by_email(email):
        return False, "An account with this email already exists."

    password_hash = generate_password_hash(password)

    try:
        create_user(
            name=name,
            email=email,
            password_hash=password_hash,
            role="manager"
        )

        return True, "Manager account created successfully!"

    except sqlite3.IntegrityError:
        return False, "Unable to create manager account."


# ==========================================
# 4. SECURE RENDER MANAGER SETUP
# ==========================================

def bootstrap_manager_account():

    name = os.getenv("MANAGER_NAME", "").strip()
    email = os.getenv("MANAGER_EMAIL", "").strip().lower()
    password = os.getenv("MANAGER_PASSWORD", "")

    # Do nothing if setup variables are absent.
    if not any([name, email, password]):
        return

    # All three values must be provided.
    if not all([name, email, password]):
        raise ValueError(
            "MANAGER_NAME, MANAGER_EMAIL and MANAGER_PASSWORD "
            "must all be configured."
        )

    existing_user = get_user_by_email(email)

    if existing_user:

        if existing_user["role"] != "manager":
            raise ValueError(
                "The configured manager email belongs to a non-manager account."
            )

        print("Manager account already exists.")
        return

    success, message = create_manager_account(
        name=name,
        email=email,
        password=password
    )

    if not success:
        raise RuntimeError(message)

    print("Manager account created successfully.")
