from flask import Flask, render_template, request, session, redirect, url_for
import mysql.connector
import joblib
import pandas as pd
import os
from werkzeug.security import generate_password_hash, check_password_hash

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing from .env")

# =========================================================
# ML MODEL
# =========================================================

MODEL_PATH = os.path.join("ml", "career_model.pkl")
PREPROCESSOR_PATH = os.path.join("ml", "preprocessor.pkl")

model = joblib.load(MODEL_PATH)
preprocessor = joblib.load(PREPROCESSOR_PATH)


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_db_connection():

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.getenv("DB_PASSWORD"),
        database="student_career_db"
    )

    return connection


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    return render_template("index.html")


# =========================================================
# TEST DATABASE
# =========================================================

@app.route("/test-db")
def test_db():

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM careers")

    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return f"Database Connected! Careers Available: {result[0]}"


# =========================================================
# REGISTER
# =========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])
        degree = request.form["degree"]
        interest = request.form["interest"]
        experience = request.form["experience"]

        connection = get_db_connection()
        cursor = connection.cursor()

        # Check existing email
        cursor.execute(
            "SELECT id FROM students WHERE email = %s",
            (email,)
        )

        existing_student = cursor.fetchone()

        if existing_student:

            cursor.close()
            connection.close()

            return render_template(
                "register.html",
                message="Email already registered!"
            )

        # Insert student
        query = """
        INSERT INTO students
        (name, email, password, degree, interest, experience)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            name,
            email,
            password,
            degree,
            interest,
            experience
        )

        cursor.execute(query, values)

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("login"))

    return render_template("register.html")



# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM students WHERE email = %s",
                (email,)
            )

            student = cursor.fetchone()

            if student:
                stored_password = student["password"]

                # Check hashed password first
                try:
                    password_valid = check_password_hash(
                        stored_password, password
                    )
                except (ValueError, TypeError):
                    password_valid = False

                # Migrate an existing plain-text password after valid login
                if not password_valid and stored_password == password:
                    hashed_password = generate_password_hash(password)

                    cursor.execute(
                        "UPDATE students SET password = %s WHERE id = %s",
                        (hashed_password, student["id"])
                    )
                    connection.commit()
                    password_valid = True

            else:
                password_valid = False

        finally:
            cursor.close()
            connection.close()

        if student and password_valid:
            session.clear()
            session["student_id"] = student["id"]
            session["student_name"] = student["name"]
            session["student_email"] = student["email"]

            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            message="Invalid Email or Password"
        )

    return render_template("login.html")
# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():

    # Check login
    if "student_id" not in session:

        return redirect(url_for("login"))

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT *
    FROM students
    WHERE id = %s
    """

    cursor.execute(
        query,
        (session["student_id"],)
    )

    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if not student:

        session.clear()

        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        student=student
    )


# =========================================================
# SKILL GAP ANALYSIS
# =========================================================

@app.route("/skill-gap")
def skill_gap():

    if "student_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Get student
    cursor.execute(
        """
        SELECT *
        FROM students
        WHERE id = %s
        """,
        (session["student_id"],)
    )

    student = cursor.fetchone()

    # Get student skills
    cursor.execute(
        """
        SELECT skill_name
        FROM student_skills
        WHERE student_id = %s
        """,
        (session["student_id"],)
    )

    skill_rows = cursor.fetchall()

    student_skills = [
        row["skill_name"]
        for row in skill_rows
    ]

    # Get careers
    cursor.execute(
        "SELECT * FROM careers"
    )

    careers = cursor.fetchall()

    cursor.close()
    connection.close()


    # ---------------- ML PREDICTION ----------------

    skill_columns = [
        "Python",
        "SQL",
        "Excel",
        "Java",
        "HTML",
        "CSS",
        "JavaScript",
        "Machine_Learning",
        "Pandas",
        "NumPy",
        "Power_BI",
        "Flask",
        "Spring_Boot",
        "Git",
        "Statistics"
    ]

    input_data = {}

    for skill in skill_columns:
        input_data[skill] = 0

    for skill in student_skills:

        if skill in input_data:
            input_data[skill] = 1

    input_data["Interest"] = student["interest"]

    input_df = pd.DataFrame([input_data])

    processed_data = preprocessor.transform(input_df)

    prediction = model.predict(processed_data)

    recommended_career = prediction[0]


    # ---------------- SKILL GAP ----------------

    matched_skills = []
    missing_skills = []

    match_percentage = 0


    for career in careers:

        if career["career_name"] == recommended_career:

            required_skills = career["required_skills"].split(",")

            required_skills = [
                skill.strip()
                for skill in required_skills
            ]

            for skill in required_skills:

                if skill == "Power BI":
                    check_skill = "Power_BI"
                else:
                    check_skill = skill

                if check_skill in student_skills:

                    matched_skills.append(skill)

                else:

                    missing_skills.append(skill)


            if required_skills:

                match_percentage = round(
                    len(matched_skills)
                    / len(required_skills)
                    * 100
                )

            break


    return render_template(
        "skill_gap.html",
        student=student,
        career=recommended_career,
        match_percentage=match_percentage,
        matched_skills=matched_skills,
        missing_skills=missing_skills
    )


# =========================================================
# STUDENT SKILLS
# =========================================================

@app.route("/skills", methods=["GET", "POST"])
def skills():

    if "student_id" not in session:
        return redirect(url_for("login"))

    all_skills = [
        "Python",
        "SQL",
        "Excel",
        "Java",
        "HTML",
        "CSS",
        "JavaScript",
        "Machine_Learning",
        "Pandas",
        "NumPy",
        "Power_BI",
        "Flask",
        "Spring_Boot",
        "Git",
        "Statistics"
    ]

    if request.method == "POST":

        selected_skills = request.form.getlist("skills")

        student_id = session["student_id"]

        connection = get_db_connection()
        cursor = connection.cursor()

        # Delete previous skills
        cursor.execute(
            """
            DELETE FROM student_skills
            WHERE student_id = %s
            """,
            (student_id,)
        )

        # Insert selected skills
        for skill in selected_skills:

            cursor.execute(
                """
                INSERT INTO student_skills
                (student_id, skill_name)
                VALUES (%s, %s)
                """,
                (student_id, skill)
            )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("recommend"))

    # Convert list to format expected by HTML
    skills = []

    for skill in all_skills:
        skills.append({
            "skill_name": skill
        })

    return render_template(
        "skills.html",
        skills=skills
    )

# =========================================================
# CAREER RECOMMENDATION
# =========================================================

@app.route("/recommend")
def recommend():

    # Check login
    if "student_id" not in session:

        return redirect(url_for("login"))

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)


    # -----------------------------------------------------
    # GET STUDENT
    # -----------------------------------------------------

    cursor.execute(
        "SELECT * FROM students WHERE id = %s",
        (session["student_id"],)
    )

    student = cursor.fetchone()


    # -----------------------------------------------------
    # GET STUDENT SKILLS
    # -----------------------------------------------------

    cursor.execute(
        """
        SELECT skill_name
        FROM student_skills
        WHERE student_id = %s
        """,
        (session["student_id"],)
    )

    student_skill_rows = cursor.fetchall()

    student_skills = []

    for row in student_skill_rows:

        student_skills.append(
            row["skill_name"]
        )


    # -----------------------------------------------------
    # GET CAREERS
    # -----------------------------------------------------

    cursor.execute(
        "SELECT * FROM careers"
    )

    careers = cursor.fetchall()

    cursor.close()
    connection.close()


    # =====================================================
    # ML PREDICTION
    # =====================================================

    skill_columns = [

        "Python",
        "SQL",
        "Excel",
        "Java",
        "HTML",
        "CSS",
        "JavaScript",
        "Machine_Learning",
        "Pandas",
        "NumPy",
        "Power_BI",
        "Flask",
        "Spring_Boot",
        "Git",
        "Statistics"

    ]


    # Create input dictionary
    input_data = {}

    for skill in skill_columns:

        input_data[skill] = 0


    # Add student's skills
    for skill in student_skills:

        if skill in input_data:

            input_data[skill] = 1


    # Add interest
    input_data["Interest"] = student["interest"]


    # Convert to DataFrame
    input_df = pd.DataFrame(
        [input_data]
    )


    # Preprocess
    processed_data = preprocessor.transform(
        input_df
    )


    # Predict
    prediction = model.predict(
        processed_data
    )

    recommended_career = prediction[0]


    # =====================================================
    # MATCH PERCENTAGE
    # =====================================================

    match_percentage = 0

    missing_skills = []

    matched_skills = []


    for career in careers:

        if career["career_name"] == recommended_career:

            required_skills = career["required_skills"].split(",")

            required_skills = [
                skill.strip()
                for skill in required_skills
            ]


            for skill in required_skills:

                # Power BI database name handling
                if skill == "Power BI":

                    check_skill = "Power_BI"

                else:

                    check_skill = skill


                # Check student's skill
                if check_skill in student_skills:

                    matched_skills.append(
                        skill
                    )

                else:

                    missing_skills.append(
                        skill
                    )


            # Calculate match percentage
            if len(required_skills) > 0:

                match_percentage = round(
                    (
                        len(matched_skills)
                        /
                        len(required_skills)
                    ) * 100
                )

            break


    # =====================================================
    # GET RECOMMENDED COURSES
    # =====================================================

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    recommended_courses = []


    for skill in missing_skills:

        # Power BI naming
        if skill == "Power BI":

            search_skill = "Power BI"

        else:

            search_skill = skill


        cursor.execute(
            """
            SELECT *
            FROM courses
            WHERE skill_name = %s
            """,
            (search_skill,)
        )

        courses = cursor.fetchall()


        recommended_courses.extend(
            courses
        )


    cursor.close()
    connection.close()

    # =====================================================
    # SAVE RECOMMENDATION HISTORY
    # =====================================================

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO recommendation_history
        (student_id, career, match_percentage)
        VALUES (%s, %s, %s)
        """,
        (
            session["student_id"],
            recommended_career,
            match_percentage
        )
    )

    connection.commit()

    cursor.close()
    connection.close()

    # =====================================================
    # SEND DATA TO HTML
    # =====================================================

    return render_template(
        "recommendation.html",
        student=student,
        career=recommended_career,
        match_percentage=match_percentage,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        recommended_courses=recommended_courses
    )

# =========================================================
# RECOMMENDATION HISTORY
# =========================================================

@app.route("/history")
def history():

    if "student_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            career,
            match_percentage,
            recommended_date
        FROM recommendation_history
        WHERE student_id = %s
        ORDER BY recommended_date DESC
        """,
        (session["student_id"],)
    )

    history_data = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "history.html",
        history=history_data
    )


# =========================================================
# ADMIN LOGIN
# =========================================================

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT *
                FROM admins
                WHERE username = %s
                """,
                (username,)
            )

            admin = cursor.fetchone()
            password_valid = False

            if admin:
                stored_password = admin["password"]

                # Verify a hashed password
                try:
                    password_valid = check_password_hash(
                        stored_password, password
                    )
                except (ValueError, TypeError):
                    password_valid = False

                # Migrate a legacy plain-text password after valid login
                if not password_valid and stored_password == password:
                    hashed_password = generate_password_hash(password)

                    cursor.execute(
                        """
                        UPDATE admins
                        SET password = %s
                        WHERE id = %s
                        """,
                        (hashed_password, admin["id"])
                    )

                    connection.commit()
                    password_valid = True

        finally:
            cursor.close()
            connection.close()

        if admin and password_valid:
            session.clear()
            session["admin_id"] = admin["id"]
            session["admin_username"] = admin["username"]

            return redirect(url_for("admin_dashboard"))

        return render_template(
            "admin_login.html",
            message="Invalid Admin Username or Password"
        )

    return render_template("admin_login.html")

# =========================================================
# ADMIN DASHBOARD
# =========================================================

@app.route("/admin-dashboard")
def admin_dashboard():

    # Check admin login
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # ---------------- STUDENTS ----------------

        cursor.execute(
            """
            SELECT id, name, email, degree, interest, experience
            FROM students
            ORDER BY id DESC
            """
        )

        students = cursor.fetchall()

        # ---------------- CAREERS ----------------

        cursor.execute(
            "SELECT * FROM careers"
        )

        careers = cursor.fetchall()

        # ---------------- COURSES ----------------

        cursor.execute(
            "SELECT * FROM courses"
        )

        courses = cursor.fetchall()

        # ---------------- RECOMMENDATION HISTORY ----------------

        cursor.execute(
            """
            SELECT
                rh.*,
                s.name,
                s.email
            FROM recommendation_history rh
            JOIN students s
            ON rh.student_id = s.id
            ORDER BY rh.recommended_date DESC
            """
        )

        history = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "admin_dashboard.html",
        students=students,
        careers=careers,
        courses=courses,
        history=history
    )
# =========================================================
# ADMIN LOGOUT
# =========================================================

@app.route("/admin-logout")
def admin_logout():

    session.pop("admin_id", None)
    session.pop("admin_username", None)

    return redirect(url_for("admin_login"))




# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("home")
    )


# =========================================================
# RUN FLASK
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )