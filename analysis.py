import os
from collections import Counter
import matplotlib.pyplot as plt

# простые словари для русского языка
positive_words = [
    "хорош", "удоб", "нрав", "отлич", "класс",
    "быстр", "понят", "полез", "супер", "круто"
]

negative_words = [
    "плох", "ужас", "медлен", "лаг", "ошиб",
    "баг", "завис", "проблем", "упал", "неработ"
]


def analyze_sentiment(text: str) -> str:
    if not text:
        return "нейтральная"

    t = text.lower()
    score = 0

    for w in positive_words:
        if w in t:
            score += 1

    for w in negative_words:
        if w in t:
            score -= 1

    if score > 0:
        return "положительная"
    elif score < 0:
        return "отрицательная"
    else:
        return "нейтральная"


# -------------------------------
# СТАТИСТИКА
# -------------------------------
def calculate_review_statistics(reviews):
    total = len(reviews)
    if total == 0:
        return {}

    avg_rating = sum(r["rating"] for r in reviews) / total
    sentiments = Counter(r["sentiment"] for r in reviews)

    return {
        "total": total,
        "avg_rating": round(avg_rating, 2),
        "sentiments": sentiments
    }


# -------------------------------
# ГРАФИКИ
# -------------------------------
def ensure_charts_dir():
    charts_dir = os.path.join("static", "charts")
    os.makedirs(charts_dir, exist_ok=True)
    return charts_dir


def build_rating_chart(reviews):
    # рейтинг 1-5 (быстрые отзывы)
    ratings = [r["rating"] for r in reviews]
    counts = Counter(ratings)
    x = list(range(1, 6))
    y = [counts.get(i, 0) for i in x]

    plt.figure(figsize=(6, 4))
    plt.bar(x, y)
    plt.xticks(x)
    plt.xlabel("Оценка (звёзды)")
    plt.ylabel("Количество отзывов")
    plt.title("Распределение оценок (1–5)")

    charts_dir = ensure_charts_dir()
    path = os.path.join(charts_dir, "ratings_1_5.png")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
    return path


def build_sentiment_chart(reviews):
    sentiments = [r["sentiment"] for r in reviews]
    counts = Counter(sentiments)
    labels = list(counts.keys())
    sizes = [counts[k] for k in labels]

    plt.figure(figsize=(5, 5))
    plt.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=90)
    plt.title("Тональность отзывов")

    charts_dir = ensure_charts_dir()
    path = os.path.join(charts_dir, "sentiments.png")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
    return path


def build_survey_app_chart(surveys):
    # app_score 1-10
    scores = [s["app_score"] for s in surveys if s["app_score"] is not None]
    counts = Counter(scores)
    x = list(range(1, 11))
    y = [counts.get(i, 0) for i in x]

    plt.figure(figsize=(8, 4))
    plt.bar(x, y)
    plt.xticks(x)
    plt.xlabel("Оценка приложения (1–10)")
    plt.ylabel("Количество ответов")
    plt.title("Распределение оценок приложения (1–10)")

    charts_dir = ensure_charts_dir()
    path = os.path.join(charts_dir, "survey_app_1_10.png")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
    return path


def build_interface_chart(surveys):
    # interface_score 1-5
    scores = [s["interface_score"] for s in surveys if s["interface_score"] is not None]
    counts = Counter(scores)
    x = list(range(1, 6))
    y = [counts.get(i, 0) for i in x]

    plt.figure(figsize=(6, 4))
    plt.bar(x, y)
    plt.xticks(x)
    plt.xlabel("Оценка интерфейса (1–5)")
    plt.ylabel("Количество ответов")
    plt.title("Распределение оценок интерфейса")

    charts_dir = ensure_charts_dir()
    path = os.path.join(charts_dir, "interface_1_5.png")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
    return path


# -------------------------------
# ВЫВОДЫ (подробные)
# -------------------------------
def generate_conclusions(reviews, surveys):
    conclusions = []

    # --- reviews part ---
    if not reviews and not surveys:
        return ["Недостаточно данных для формирования выводов."]

    if reviews:
        stats = calculate_review_statistics(reviews)
        conclusions.append(f"По быстрым отзывам: всего {stats['total']} отзывов, средняя оценка {stats['avg_rating']} из 5.")
        pos = stats['sentiments'].get("положительная", 0)
        neg = stats['sentiments'].get("отрицательная", 0)
        neu = stats['sentiments'].get("нейтральная", 0)
        conclusions.append(f"Тональность: положительных {pos}, нейтральных {neu}, негативных {neg}.")

    # --- surveys part ---
    if surveys:
        total_s = len(surveys)
        app_scores = [s["app_score"] for s in surveys if s["app_score"] is not None]
        interface_scores = [s["interface_score"] for s in surveys if s["interface_score"] is not None]

        if app_scores:
            avg_app = sum(app_scores) / len(app_scores)
            conclusions.append(f"По результатам анкеты: средняя оценка приложения {avg_app:.2f} из 10 (на {round(avg_app/10*100)}% удовлетворённости).")

        if interface_scores:
            avg_iface = sum(interface_scores) / len(interface_scores)
            conclusions.append(f"Средняя оценка интерфейса: {avg_iface:.2f} из 5.")

        # частые использованные функции
        features = [s["most_used_feature"] for s in surveys if s.get("most_used_feature")]
        if features:
            most_common = Counter(features).most_common(3)
            top = ", ".join(f"{name} ({count})" for name, count in most_common)
            conclusions.append(f"Чаще всего используются функции: {top}.")

        # частые проблемы (improvement_area)
        improvements = []
        for s in surveys:
            if s.get("improvement_area"):
                # поле может содержать несколько через запятую
                parts = [p.strip() for p in s["improvement_area"].split(",") if p.strip()]
                improvements.extend(parts)
        if improvements:
            impro_common = Counter(improvements).most_common(5)
            top_impr = ", ".join(f"{name} ({count})" for name, count in impro_common)
            conclusions.append(f"Наиболее часто запрашиваемые улучшения: {top_impr}.")

        # проблемы тех частей
        had_issues_count = sum(1 for s in surveys if s.get("had_issues"))
        if had_issues_count:
            conclusions.append(f"{had_issues_count} пользователей указали, что сталкивались с техническими проблемами.")

    # общий вывод / рекомендации
    if reviews:
        avg = stats['avg_rating']
        if avg >= 4:
            conclusions.append("В целом приложение оценивается положительно — рекомендуется продолжать развитие текущего функционала и работать над стабильностью.")
        elif avg >= 3:
            conclusions.append("Оценки среднего уровня — рекомендуется улучшить пользовательский опыт и устранить отмеченные недостатки.")
        else:
            conclusions.append("Низкие оценки — необходимо провести детальный анализ ошибок и приоритетно исправлять критичные баги.")

    return conclusions
