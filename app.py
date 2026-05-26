from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import bcrypt
from datetime import timedelta
from dotenv import load_dotenv

from database import get_db, init_db, save_history
from model_utils import load_ai_detector, predict_ai_text
from groq_utils import humanize_text, fix_grammar, summarize_text, translate_text

from plagiarism_tool import load_plagiarism_model, predict_plagiarism

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "default_secret_key")
app.permanent_session_lifetime = timedelta(minutes=30)


def login_required():
    return "user_id" in session


@app.route("/")
def index():
    if login_required():
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if login_required():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email or not password or not confirm_password:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return render_template("register.html")

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        conn = get_db()

        if conn is None:
            flash("Database connection failed.", "error")
            return render_template("register.html")

        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (full_name, email, password) VALUES (%s, %s, %s)",
                (full_name, email, hashed_password)
            )
            conn.commit()
            flash("Account created successfully. Please login.", "success")
            return redirect(url_for("login"))

        except Exception as e:
            print(e)
            flash("Email already exists or database error.", "error")

        finally:
            cursor.close()
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if login_required():
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Email and password are required.", "error")
            return render_template("login.html")

        conn = get_db()

        if conn is None:
            flash("Database connection failed.", "error")
            return render_template("login.html")

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()

        finally:
            cursor.close()
            conn.close()

        if user and bcrypt.checkpw(password.encode("utf-8"), user["password"].encode("utf-8")):
            session.permanent = True
            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["user_email"] = user["email"]

            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if not login_required():
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    return render_template("dashboard.html")


@app.route("/ai-detector", methods=["GET", "POST"])
def ai_detector():
    if not login_required():
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    output = None
    input_text = ""

    if request.method == "POST":
        input_text = request.form.get("text", "").strip()

        if len(input_text.split()) < 10:
            flash("Please enter at least 10 words.", "error")
        else:
            output = predict_ai_text(input_text)

            history_output = str(output)
            save_history(session["user_id"], "AI Detector", input_text, history_output)

    return render_template("ai_detector.html", output=output, input_text=input_text)


@app.route("/humanizer", methods=["GET", "POST"])
def humanizer():
    if not login_required():
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    output = None
    input_text = ""

    if request.method == "POST":
        input_text = request.form.get("text", "").strip()

        if not input_text:
            flash("Please enter text.", "error")
        else:
            output = humanize_text(input_text)
            save_history(session["user_id"], "Humanizer", input_text, output)

    return render_template("humanizer.html", output=output, input_text=input_text)


@app.route("/grammar", methods=["GET", "POST"])
def grammar():
    if not login_required():
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    output = None
    input_text = ""

    if request.method == "POST":
        input_text = request.form.get("text", "").strip()

        if not input_text:
            flash("Please enter text.", "error")
        else:
            output = fix_grammar(input_text)
            save_history(session["user_id"], "Grammar Checker", input_text, output)

    return render_template("grammar.html", output=output, input_text=input_text)


@app.route("/summarizer", methods=["GET", "POST"])
def summarizer():
    if not login_required():
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    output = None
    input_text = ""

    if request.method == "POST":
        input_text = request.form.get("text", "").strip()

        if not input_text:
            flash("Please enter text.", "error")
        else:
            output = summarize_text(input_text)
            save_history(session["user_id"], "Summarizer", input_text, output)

    return render_template("summarizer.html", output=output, input_text=input_text)


@app.route("/translator", methods=["GET", "POST"])
def translator():
    if not login_required():
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    output = None
    input_text = ""
    language = "Hindi"

    if request.method == "POST":
        input_text = request.form.get("text", "").strip()
        language = request.form.get("language", "Hindi")

        if not input_text:
            flash("Please enter text.", "error")
        else:
            output = translate_text(input_text, language)
            save_history(session["user_id"], f"Translator - {language}", input_text, output)

    return render_template("translator.html", output=output, input_text=input_text, language=language)


@app.route("/history")
def history():
    if not login_required():
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    conn = get_db()
    records = []

    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM history
                WHERE user_id = %s
                ORDER BY created_at DESC
                """,
                (session["user_id"],)
            )
            records = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    return render_template("history.html", records=records)

@app.route("/plagiarism", methods=["GET", "POST"])
def plagiarism():
    if not login_required():
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    output = None
    source_text = ""
    check_text = ""

    if request.method == "POST":
        source_text = request.form.get("source_text", "").strip()
        check_text = request.form.get("check_text", "").strip()

        if not source_text or not check_text:
            flash("Please enter both source text and text to check.", "error")
        else:
            output = predict_plagiarism(source_text, check_text)

            if output and not output.get("error"):
                save_history(
                    session["user_id"],
                    "Plagiarism Checker",
                    f"Source Text:\n{source_text}\n\nCheck Text:\n{check_text}",
                    str(output)
                )

    return render_template(
        "plagiarism.html",
        output=output,
        source_text=source_text,
        check_text=check_text
    )


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    load_ai_detector()
    load_plagiarism_model()
    app.run(debug=True, port=5000)