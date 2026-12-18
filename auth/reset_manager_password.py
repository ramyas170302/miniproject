
import sqlite3
from pathlib import Path
from getpass import getpass
from werkzeug.security import generate_password_hash

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "complaints.db"


def reset_manager_password():
    print("\n--- Manager Password Reset ---")

    email = input("Enter your manager email: ").strip().lower()

    new_password = getpass("Enter your new password: ")
    confirm_password = getpass("Confirm your new password: ")

    if len(new_password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if new_password != confirm_password:
        print("Passwords do not match.")
        return

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE email = ? AND role = ?",
        (email, "manager")
    )

    manager = cursor.fetchone()

    if manager is None:
        print("Manager account not found. Check your manager email.")
        connection.close()
        return

    password_hash = generate_password_hash(new_password)

    cursor.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (password_hash, manager[0])
    )

    connection.commit()
    connection.close()

    print("\nManager password changed successfully!")


if __name__ == "__main__":
    reset_manager_password()
