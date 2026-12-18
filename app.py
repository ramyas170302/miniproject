
import os
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from email_validator import validate_email, EmailNotValidError

from agents.workflow import complaint_workflow
from config.settings import SECRET_KEY
from services.email_service import send_complaint_email

from auth.authentication import (
    register_citizen,
    authenticate_user,
    bootstrap_manager_account
)

from database.db import (
    initialize_database,
    insert_departments,
    get_connection,
    get_department_by_category,
    create_complaint,
    get_user_complaints,
    get_all_complaints,
    update_complaint
)


# ==========================================
# 1. FLASK APPLICATION CONFIGURATION
# ==========================================

if not SECRET_KEY:
    raise ValueError(
        "SECRET_KEY is missing. Check your environment variables."
    )

app = Flask(__name__)

app.secret_key = SECRET_KEY

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("RENDER", "").lower() == "true"
)

ADMIN_EMAIL = os.getenv(
    "COMPLAINT_ADMIN_EMAIL", ""
).strip()

if not ADMIN_EMAIL:
    raise ValueError(
        "COMPLAINT_ADMIN_EMAIL is missing from environment variables."
    )


# ==========================================
# 2. DATABASE INITIALIZATION
# ==========================================

try:
    initialize_database()

    insert_departments()

    # Create manager account if it does not already exist.
    bootstrap_manager_account()

    app.logger.info(
        "Database initialized successfully."
    )

except Exception:
    app.logger.exception(
        "Database initialization failed."
    )
    raise


# ==========================================
# 3. SUPPORTED CATEGORIES AND LANGUAGES
# ==========================================

ALLOWED_CATEGORIES = [
    "Garbage",
    "Water",
    "Electricity",
    "Road",
    "Streetlight",
    "Drainage"
]

ALLOWED_LANGUAGES = [
    "English",
    "Kannada",
    "Hindi"
]

ALLOWED_PRIORITIES = [
    "High",
    "Medium",
    "Low"
]

ALLOWED_STATUSES = [
    "Pending",
    "In Progress",
    "Resolved"
]


# ==========================================
# 4. LOGIN AND ROLE PROTECTION
# ==========================================

def login_required(required_role=None):

    def decorator(view_function):

        @wraps(view_function)
        def wrapper(*args, **kwargs):

            if not session.get("user_id"):

                flash(
                    "Please log in to continue.",
                    "error"
                )

                if required_role == "manager":
                    return redirect(
                        url_for("manager_login")
                    )

                return redirect(
                    url_for("citizen_login")
                )

            if (
                required_role
                and session.get("role") != required_role
            ):

                flash(
                    "You are not authorized to access this page.",
                    "error"
                )

                if session.get("role") == "manager":
                    return redirect(
                        url_for("manager_dashboard")
                    )

                return redirect(
                    url_for("home")
                )

            return view_function(*args, **kwargs)

        return wrapper

    return decorator


# ==========================================
# 5. HOME PAGE
# ==========================================

@app.route("/")
@login_required("citizen")
def home():

    return render_template("index.html")


# ==========================================
# 6. ABOUT PAGE
# ==========================================

@app.route("/about")
def about():

    return render_template("about.html")


# ==========================================
# 7. CITIZEN REGISTRATION
# ==========================================

@app.route(
    "/citizen-register",
    methods=["GET", "POST"]
)
def citizen_register():

    if request.method == "POST":

        name = request.form.get(
            "name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not name or not email or not password or not confirm_password:

            flash(
                "All fields are required.",
                "error"
            )

            return render_template(
                "citizen_register.html"
            )

        if len(name) > 100:

            flash(
                "Name must not exceed 100 characters.",
                "error"
            )

            return render_template(
                "citizen_register.html"
            )

        if len(email) > 254:

            flash(
                "Email address is too long.",
                "error"
            )

            return render_template(
                "citizen_register.html"
            )

        try:

            validate_email(
                email,
                check_deliverability=False
            )

        except EmailNotValidError:

            flash(
                "Please enter a valid email address.",
                "error"
            )

            return render_template(
                "citizen_register.html"
            )

        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "error"
            )

            return render_template(
                "citizen_register.html"
            )

        success, message = register_citizen(
            name=name,
            email=email,
            password=password
        )

        if success:

            flash(message, "success")

            return redirect(
                url_for("citizen_login")
            )

        flash(message, "error")

    return render_template(
        "citizen_register.html"
    )


# ==========================================
# 8. CITIZEN LOGIN
# ==========================================

@app.route(
    "/citizen-login",
    methods=["GET", "POST"]
)
def citizen_login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        user, message = authenticate_user(
            email=email,
            password=password,
            expected_role="citizen"
        )

        if user:

            session.clear()

            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            flash(
                "Welcome! You are logged in.",
                "success"
            )

            return redirect(
                url_for("home")
            )

        flash(message, "error")

    return render_template(
        "citizen_login.html"
    )


# ==========================================
# 9. MANAGER LOGIN
# ==========================================

@app.route(
    "/manager-login",
    methods=["GET", "POST"]
)
def manager_login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        user, message = authenticate_user(
            email=email,
            password=password,
            expected_role="manager"
        )

        if user:

            session.clear()

            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            flash(
                "Manager login successful.",
                "success"
            )

            return redirect(
                url_for("manager_dashboard")
            )

        flash(message, "error")

    return render_template(
        "manager_login.html"
    )


# ==========================================
# 10. CITIZEN DASHBOARD
# ==========================================

@app.route("/citizen-dashboard")
@login_required("citizen")
def citizen_dashboard():

    complaints = get_user_complaints(
        session["user_id"]
    )

    user = {
        "id": session["user_id"],
        "name": session["name"],
        "role": session["role"]
    }

    return render_template(
        "citizen_dashboard.html",
        user=user,
        complaints=complaints
    )


# ==========================================
# 11. MANAGER DASHBOARD
# ==========================================

@app.route("/manager-dashboard")
@login_required("manager")
def manager_dashboard():

    complaints = get_all_complaints()

    user = {
        "id": session["user_id"],
        "name": session["name"],
        "role": session["role"]
    }

    return render_template(
        "manager_dashboard.html",
        user=user,
        complaints=complaints
    )


# ==========================================
# 12. SUBMIT CITIZEN COMPLAINT
# ==========================================

@app.route("/submit", methods=["POST"])
@login_required("citizen")
def submit_complaint():

    try:

        connection = get_connection()

        try:

            citizen_row = connection.execute(
                """
                SELECT *
                FROM users
                WHERE id = ? AND role = 'citizen'
                """,
                (session["user_id"],)
            ).fetchone()

            citizen = (
                dict(citizen_row)
                if citizen_row else None
            )

        finally:

            connection.close()

        if not citizen:

            session.clear()

            flash(
                "Account not found. Please log in again.",
                "error"
            )

            return redirect(
                url_for("citizen_login")
            )

        citizen_name = citizen["name"]
        citizen_email = citizen["email"]

        category = request.form.get(
            "category", ""
        ).strip()

        language = request.form.get(
            "language", ""
        ).strip()

        complaint = request.form.get(
            "complaint", ""
        ).strip()

        if not category or not language or not complaint:

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(
                url_for("home")
            )

        if category not in ALLOWED_CATEGORIES:

            flash(
                "Please select a valid complaint category.",
                "error"
            )

            return redirect(
                url_for("home")
            )

        if language not in ALLOWED_LANGUAGES:

            flash(
                "Please select a valid language.",
                "error"
            )

            return redirect(
                url_for("home")
            )

        if len(complaint) > 2000:

            flash(
                "Complaint must not exceed 2000 characters.",
                "error"
            )

            return redirect(
                url_for("home")
            )

        result = complaint_workflow.invoke({

            "citizen_name": citizen_name,
            "citizen_email": citizen_email,
            "complaint": complaint,
            "category": category,
            "language": language,

            "translated_complaint": "",
            "department": "",
            "department_email": "",
            "priority": "Medium",
            "priority_reason": "",
            "drafted_email": ""

        })

        department = result["department"]

        drafted_email = result["drafted_email"]

        priority = result.get(
            "priority",
            "Medium"
        )

        priority_reason = result.get(
            "priority_reason",
            "Manual review required."
        )

        if department not in ALLOWED_CATEGORIES:

            flash(
                "We could not identify a valid department.",
                "error"
            )

            return redirect(
                url_for("home")
            )

        if priority not in ALLOWED_PRIORITIES:

            priority = "Medium"

            priority_reason = (
                "Invalid AI result. Manual review required."
            )

        session["complaint_review"] = {

            "user_id": session["user_id"],
            "citizen_name": citizen_name,
            "citizen_email": citizen_email,
            "complaint": complaint,
            "category": department,
            "department": department,
            "department_email": ADMIN_EMAIL,
            "priority": priority,
            "priority_reason": priority_reason,
            "language": language,
            "drafted_email": drafted_email,
            "saved_complaint_id": None

        }

        return render_template(
            "review.html",
            citizen_name=citizen_name,
            citizen_email=citizen_email,
            complaint=complaint,
            department=department,
            department_email=ADMIN_EMAIL,
            drafted_email=drafted_email,
            priority=priority,
            priority_reason=priority_reason
        )

    except Exception:

        app.logger.exception(
            "Complaint processing failed"
        )

        flash(
            "Something went wrong while processing your complaint.",
            "error"
        )

        return redirect(
            url_for("home")
        )


# ==========================================
# 13. CITIZEN APPROVES AND SENDS EMAIL
# ==========================================

@app.route(
    "/send-email",
    methods=["POST"]
)
@login_required("citizen")
def send_email():

    review_data = session.get(
        "complaint_review"
    )

    if not review_data:

        flash(
            "Your complaint review session has expired.",
            "error"
        )

        return redirect(
            url_for("home")
        )

    if review_data["user_id"] != session["user_id"]:

        session.pop(
            "complaint_review",
            None
        )

        flash(
            "Unauthorized complaint access.",
            "error"
        )

        return redirect(
            url_for("home")
        )

    subject = request.form.get(
        "subject", ""
    ).strip()

    email_body = request.form.get(
        "email_body", ""
    ).strip()

    if not subject or not email_body:

        flash(
            "Email subject and message cannot be empty.",
            "error"
        )

        return render_template(
            "review.html",
            citizen_name=review_data["citizen_name"],
            citizen_email=review_data["citizen_email"],
            complaint=review_data["complaint"],
            department=review_data["department"],
            department_email=ADMIN_EMAIL,
            drafted_email=email_body,
            priority=review_data["priority"],
            priority_reason=review_data["priority_reason"]
        )

    if len(subject) > 200 or len(email_body) > 10000:

        flash(
            "Subject or email content exceeds the allowed length.",
            "error"
        )

        return render_template(
            "review.html",
            citizen_name=review_data["citizen_name"],
            citizen_email=review_data["citizen_email"],
            complaint=review_data["complaint"],
            department=review_data["department"],
            department_email=ADMIN_EMAIL,
            drafted_email=email_body,
            priority=review_data["priority"],
            priority_reason=review_data["priority_reason"]
        )

    try:

        if review_data["saved_complaint_id"] is None:

            department_data = get_department_by_category(
                review_data["department"]
            )

            department_id = (
                department_data["id"]
                if department_data else None
            )

            complaint_id = create_complaint(

                user_id=review_data["user_id"],
                citizen_name=review_data["citizen_name"],
                citizen_email=review_data["citizen_email"],
                category=review_data["category"],
                description=review_data["complaint"],
                department_id=department_id,
                priority=review_data["priority"],
                priority_reason=review_data["priority_reason"]

            )

            review_data["saved_complaint_id"] = complaint_id

            session["complaint_review"] = review_data

        success, message = send_complaint_email(

            recipient_email=ADMIN_EMAIL,
            citizen_email=review_data["citizen_email"],
            subject=subject,
            email_body=email_body

        )

        if success:

            session.pop(
                "complaint_review",
                None
            )

            flash(
                "Complaint recorded and administrator email sent successfully!",
                "success"
            )

            return redirect(
                url_for("citizen_dashboard")
            )

        flash(
            "Complaint recorded, but email delivery failed: " + message,
            "error"
        )

        return render_template(
            "review.html",
            citizen_name=review_data["citizen_name"],
            citizen_email=review_data["citizen_email"],
            complaint=review_data["complaint"],
            department=review_data["department"],
            department_email=ADMIN_EMAIL,
            drafted_email=email_body,
            priority=review_data["priority"],
            priority_reason=review_data["priority_reason"]
        )

    except Exception:

        app.logger.exception(
            "Complaint saving or email sending failed"
        )

        flash(
            "The complaint could not be processed. Please contact support.",
            "error"
        )

        return redirect(
            url_for("citizen_dashboard")
        )


# ==========================================
# 14. MANAGER UPDATES COMPLAINT
# ==========================================

@app.route(
    "/manager-update-complaint/<int:complaint_id>",
    methods=["POST"]
)
@login_required("manager")
def manager_update_complaint(complaint_id):

    priority = request.form.get(
        "priority", ""
    ).strip()

    status = request.form.get(
        "status", ""
    ).strip()

    if priority not in ALLOWED_PRIORITIES:

        flash(
            "Invalid complaint priority.",
            "error"
        )

        return redirect(
            url_for("manager_dashboard")
        )

    if status not in ALLOWED_STATUSES:

        flash(
            "Invalid complaint status.",
            "error"
        )

        return redirect(
            url_for("manager_dashboard")
        )

    try:

        updated = update_complaint(
            complaint_id=complaint_id,
            priority=priority,
            status=status
        )

        if updated:

            flash(
                "Complaint updated successfully.",
                "success"
            )

        else:

            flash(
                "Complaint not found.",
                "error"
            )

    except Exception:

        app.logger.exception(
            "Manager complaint update failed"
        )

        flash(
            "Unable to update complaint.",
            "error"
        )

    return redirect(
        url_for("manager_dashboard")
    )


# ==========================================
# 15. LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(
        url_for("citizen_login")
    )


# ==========================================
# 16. RUN FLASK APPLICATION LOCALLY
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )
