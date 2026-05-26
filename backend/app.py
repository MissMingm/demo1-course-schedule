import json
import sqlite3
from pathlib import Path
from flask import Flask, jsonify, request

app = Flask(__name__, static_folder="../frontend", static_url_path="")
DATA_DIR = Path(__file__).parent.parent / "data"
DB_PATH = DATA_DIR / "courses.db"


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            teacher TEXT,
            classroom TEXT,
            day_of_week INTEGER,
            start_period INTEGER,
            end_period INTEGER,
            weeks TEXT,
            class_name TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rank INTEGER,
            title TEXT NOT NULL,
            rating REAL,
            rating_people TEXT,
            quote TEXT,
            director TEXT,
            year TEXT,
            country TEXT,
            genre TEXT
        )
    """)

    # 导入课程数据
    conn.execute("DELETE FROM courses")
    courses_path = DATA_DIR / "courses.json"
    if courses_path.exists():
        with open(courses_path, "r", encoding="utf-8") as f:
            courses = json.load(f)
        for c in courses:
            conn.execute("""
                INSERT INTO courses (course_name, teacher, classroom, day_of_week, start_period, end_period, weeks, class_name)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (c["course_name"], c["teacher"], c["classroom"],
                  c["day_of_week"], c["start_period"], c["end_period"],
                  c["weeks"], c["class_name"]))

    # 导入电影数据
    conn.execute("DELETE FROM movies")
    movies_path = DATA_DIR / "douban.json"
    if movies_path.exists():
        with open(movies_path, "r", encoding="utf-8") as f:
            movies = json.load(f)
        for m in movies:
            conn.execute("""
                INSERT INTO movies (rank, title, rating, rating_people, quote, director, year, country, genre)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (m["rank"], m["title"], m["rating"], m["rating_people"],
                  m["quote"], m["director"], m["year"], m["country"], m["genre"]))

    conn.commit()
    conn.close()


# ===== 课表 API =====

@app.route("/api/courses")
def get_courses():
    class_name = request.args.get("class", "")
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    if class_name:
        rows = conn.execute(
            "SELECT * FROM courses WHERE class_name = ? ORDER BY day_of_week, start_period",
            (class_name,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM courses ORDER BY class_name, day_of_week, start_period"
        ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


# ===== 豆瓣电影 API =====

@app.route("/api/movies")
def get_movies():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM movies ORDER BY rank").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/")
def index():
    return app.send_static_file("index.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
