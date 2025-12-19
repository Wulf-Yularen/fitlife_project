from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_connection

from analysis import (
    analyze_sentiment,
    generate_conclusions,
    build_rating_chart,
    build_sentiment_chart,
    build_survey_app_chart,
    build_interface_chart
)

app = Flask(__name__)
app.secret_key = "123456"  # Заменить на безопасный ключ в продакшне


# -------------------------------
# Главная
# -------------------------------
@app.route("/")
def index():
    message = request.args.get("message")
    return render_template("index.html", message=message)


# -------------------------------
# Быстрый отзыв (5 звёзд + текст)
# -------------------------------
@app.route("/review", methods=["GET", "POST"])
def review():
    if request.method == "POST":
        rating = request.form.get("rating")
        comment = request.form.get("comment", "").strip()

        # если rating пустая (на случай), перенаправляем обратно
        if not rating:
            return redirect(url_for("review", message="Выберите рейтинг"))

        sentiment = analyze_sentiment(comment)

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO reviews (rating, comment, sentiment, created_at) VALUES (%s, %s, %s, NOW())",
            (int(rating), comment, sentiment)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("index", message="Спасибо за отзыв!"))

    return render_template("review.html")


# -------------------------------
# Опросник (app_score 1–10, interface_score 1–5, radio list, multi-checkbox improvements)
# -------------------------------
@app.route("/survey", methods=["GET", "POST"])
def survey():
    if request.method == "POST":
        app_score = request.form.get("app_score")
        interface_score = request.form.get("interface_score")
        had_issues = request.form.get("had_issues", "нет")
        most_used_feature = request.form.get("most_used_feature", "")
        # improvement_area may be multiple (checkboxes)
        improvement_list = request.form.getlist("improvement_area")
        improvement_area = ", ".join(improvement_list)
        extra_comment = request.form.get("extra_comment", "").strip()

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO survey_results
            (app_score, interface_score, had_issues, most_used_feature, improvement_area, extra_comment, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """, (int(app_score) if app_score else None,
              int(interface_score) if interface_score else None,
              1 if had_issues in ("да", "1", "true", "yes") else 0,
              most_used_feature,
              improvement_area,
              extra_comment)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("index", message="Спасибо за участие в опросе!"))

    return render_template("survey.html")


# -------------------------------
# Авторизация (login / logout)
# -------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Введите имя пользователя и пароль")
            return render_template("login.html")

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT id, username, password_hash, role FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user.get("role", "user")
            flash("Успешный вход", "success")
            return redirect(url_for("index"))
        else:
            flash("Неверный логин или пароль", "danger")
            return render_template("login.html")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# -------------------------------
# Статистика и аналитика (только для авторизованных админов)
# -------------------------------
@app.route("/stats")
def stats():
    # Доступ только авторизованному администратору
    if "user_id" not in session or session.get("role") != "admin":
        flash("Доступ к статистике только для администратора")
        return redirect(url_for("login"))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # reviews (быстрые)
    cursor.execute("SELECT rating, sentiment, created_at FROM reviews")
    reviews = cursor.fetchall()

    # surveys
    cursor.execute("""SELECT app_score, interface_score, had_issues, most_used_feature,
                             improvement_area, extra_comment, created_at
                      FROM survey_results""")
    surveys = cursor.fetchall()

    cursor.close()
    conn.close()

    # charts (if data present)
    rating_chart = None
    sentiment_chart = None
    survey_app_chart = None
    interface_chart = None

    if reviews:
        rating_chart = build_rating_chart(reviews)           # распределение 1-5 (быстрые)
        sentiment_chart = build_sentiment_chart(reviews)   # тональность

    if surveys:
        survey_app_chart = build_survey_app_chart(surveys)   # app score 1-10
        interface_chart = build_interface_chart(surveys)    # interface 1-5

    conclusions = generate_conclusions(reviews, surveys)

    return render_template(
        "stats.html",
        rating_chart=rating_chart,
        sentiment_chart=sentiment_chart,
        survey_app_chart=survey_app_chart,
        interface_chart=interface_chart,
        conclusions=conclusions
    )


# -------------------------------
# Запуск
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
