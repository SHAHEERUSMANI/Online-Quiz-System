from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "quizsecret"

# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect("quiz.db")
    cur = conn.cursor()

    # Users Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    # Results Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS results(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        score INTEGER
    )
    """)

    conn.commit()
    conn.close()

# Initialize database
init_db()

# ---------------- QUIZ QUESTIONS ----------------

questions = [
    {
        "question": "What is the capital of Pakistan?",
        "options": ["Karachi", "Lahore", "Islamabad", "Quetta"],
        "answer": "Islamabad"
    },
    {
        "question": "Which language is used for AI?",
        "options": ["Python", "HTML", "CSS", "SQL"],
        "answer": "Python"
    },
    {
        "question": "2 + 2 = ?",
        "options": ["3", "4", "5", "6"],
        "answer": "4"
    }
]

# ---------------- LOGIN PAGE ----------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("quiz.db")
        cur = conn.cursor()

        # Check existing user
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cur.fetchone()

        # If user does not exist, create account automatically
        if not user:
            cur.execute(
                "INSERT INTO users(username, password) VALUES(?, ?)",
                (username, password)
            )
            conn.commit()

        conn.close()

        session["username"] = username

        return redirect("/dashboard")

    return render_template("login.html")

# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/")

    return render_template(
        "dashboard.html",
        username=session["username"]
    )

# ---------------- QUIZ PAGE ----------------

@app.route("/quiz", methods=["GET", "POST"])
def quiz():

    if "username" not in session:
        return redirect("/")

    if request.method == "POST":

        score = 0

        for i, q in enumerate(questions):

            selected_answer = request.form.get(str(i))

            if selected_answer == q["answer"]:
                score += 1

        conn = sqlite3.connect("quiz.db")
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO results(username, score) VALUES(?, ?)",
            (session["username"], score)
        )

        conn.commit()
        conn.close()

        return redirect(f"/result/{score}")

    return render_template(
        "quiz.html",
        questions=questions
    )

# ---------------- RESULT PAGE ----------------

@app.route("/result/<int:score>")
def result(score):

    if "username" not in session:
        return redirect("/")

    return render_template(
        "result.html",
        score=score
    )

# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(debug=True)