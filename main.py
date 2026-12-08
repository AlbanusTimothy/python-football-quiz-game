
import random
import os
from flask import Flask, render_template, redirect, url_for, request, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")


quiz = {
    "Who is the Greatest player to ever play football?": {
        "options": ["A. Madueke", "B. Nunez", "C. Messi", "D. Ronaldo"],
        "answer": "C"
    },
    "Who is the leading all time EPL goalscorer?": {
        "options": ["A. Harry Kane", "B. Erling Haaland", "C. Wayne Rooney", "D. Alan Shearer"],
        "answer": "D"
    },
    "Which player leads the EPL in most hat-tricks with 11?": {
        "options": ["A. Sergio Aguero", "B. Wayne Rooney", "C. Saka", "D. Salah"],
        "answer": "A"
    },
    "Who holds the record for most assists in a single EPL season?": {
        "options": ["A. Bruno Fernandes", "B. Kevin De Bruyne", "C. Gerrard", "D. Lampard"],
        "answer": "A"
    },
    "Which club holds the record for most points in a single EPL season with 100?": {
        "options": ["A. Man U", "B. Sunderland", "C. Arsenal", "D. Man City"],
        "answer": "D"
    }
}


def start_quiz():
    questions = list(quiz.keys())
    random.shuffle(questions)

    session["questions"] = questions
    session["current_index"] = 0
    session["score"] = 0
    session["answered"] = False


@app.route("/")
def home():
    start_quiz()
    return redirect(url_for("quiz_page"))


@app.route("/quiz")
def quiz_page():
    if "questions" not in session:
        return redirect(url_for("home"))

    questions = session["questions"]
    current_index = session["current_index"]
    total_questions = len(questions)

    if current_index >= total_questions:
        score = session["score"]
        percentage = (score / total_questions) * 100

        return render_template(
            "index.html",
            finished=True,
            score=score,
            total=total_questions,
            percentage=round(percentage, 1),
            passed=percentage >= 60
        )

    question = questions[current_index]

    return render_template(
        "index.html",
        finished=False,
        question=question,
        options=quiz[question]["options"],
        current_index=current_index,
        total=total_questions,
        answered=session.get("answered", False),
        feedback=session.get("feedback"),
        is_correct=session.get("is_correct", False)
    )


@app.route("/answer", methods=["POST"])
def answer():
    if "questions" not in session or session.get("answered"):
        return redirect(url_for("quiz_page"))

    questions = session["questions"]
    current_index = session["current_index"]

    if current_index >= len(questions):
        return redirect(url_for("quiz_page"))

    question = questions[current_index]
    user_answer = request.form.get("answer", "").upper()
    correct_answer = quiz[question]["answer"]

    if user_answer not in ["A", "B", "C", "D"]:
        return redirect(url_for("quiz_page"))

    if user_answer == correct_answer:
        session["score"] += 1
        session["feedback"] = "Excellent! You got it correct!"
        session["is_correct"] = True
    else:
        session["feedback"] = (
            f"Oops! The correct answer was {correct_answer}."
        )
        session["is_correct"] = False

    session["answered"] = True

    return redirect(url_for("quiz_page"))


@app.route("/next", methods=["POST"])
def next_question():
    if "questions" not in session or not session.get("answered"):
        return redirect(url_for("quiz_page"))

    session["current_index"] += 1
    session["answered"] = False
    session.pop("feedback", None)
    session.pop("is_correct", None)

    return redirect(url_for("quiz_page"))


@app.route("/restart", methods=["POST"])
def restart():
    session.clear()
    start_quiz()
    return redirect(url_for("quiz_page"))


if __name__ == "__main__":
    app.run(debug=True)
