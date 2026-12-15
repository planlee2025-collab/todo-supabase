import os
import sqlite3
from datetime import date, timedelta
from flask import Flask, jsonify, request, render_template

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "todo.db")

CATEGORIES = ["AI교육", "취업준비", "면접준비", "자격증", "집안일", "운동", "기타"]
PRIORITIES = ["높음", "중간", "낮음"]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as conn:
        # 이전 스키마(todos에 done 열이 있는 버전) 감지 → 초기화
        cols = [r[1] for r in conn.execute("PRAGMA table_info(todos)").fetchall()]
        if cols and "done" in cols:
            conn.execute("DROP TABLE IF EXISTS completions")
            conn.execute("DROP TABLE IF EXISTS todos")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                title      TEXT NOT NULL,
                priority   TEXT DEFAULT '중간',
                category   TEXT DEFAULT '기타',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS completions (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                todo_id INTEGER NOT NULL REFERENCES todos(id) ON DELETE CASCADE,
                date    TEXT NOT NULL,
                done    INTEGER DEFAULT 1,
                UNIQUE(todo_id, date)
            )
        """)


@app.route("/")
def index():
    return render_template("index.html",
                           categories=CATEGORIES,
                           priorities=PRIORITIES)


@app.route("/api/week")
def get_week():
    week_start_str = request.args.get("week_start")
    ws = date.fromisoformat(week_start_str)
    week_dates = [(ws + timedelta(days=i)).isoformat() for i in range(7)]

    with get_db() as conn:
        todos = conn.execute("""
            SELECT * FROM todos
            ORDER BY category,
                CASE priority WHEN '높음' THEN 1 WHEN '중간' THEN 2 ELSE 3 END,
                id
        """).fetchall()

        comps = conn.execute(
            "SELECT todo_id, date, done FROM completions WHERE date BETWEEN ? AND ?",
            (week_dates[0], week_dates[-1])
        ).fetchall()

    comp_map = {(c["todo_id"], c["date"]): c["done"] for c in comps}

    result = []
    for t in todos:
        d = dict(t)
        d["completions"] = {dt: comp_map.get((t["id"], dt), 0) for dt in week_dates}
        result.append(d)

    return jsonify(result)


@app.route("/api/todos", methods=["POST"])
def create_todo():
    data = request.get_json()
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "제목을 입력하세요"}), 400
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO todos (title, priority, category) VALUES (?, ?, ?)",
            (title, data.get("priority", "중간"), data.get("category", "기타"))
        )
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201


@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    with get_db() as conn:
        if not conn.execute("SELECT id FROM todos WHERE id = ?", (todo_id,)).fetchone():
            return jsonify({"error": "없는 항목입니다"}), 404
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    return jsonify({"message": "삭제됐습니다"})


@app.route("/api/toggle", methods=["POST"])
def toggle():
    data = request.get_json()
    todo_id = data["todo_id"]
    dt = data["date"]
    with get_db() as conn:
        conn.execute("""
            INSERT INTO completions (todo_id, date, done) VALUES (?, ?, 1)
            ON CONFLICT(todo_id, date) DO UPDATE SET done = 1 - done
        """, (todo_id, dt))
        row = conn.execute(
            "SELECT done FROM completions WHERE todo_id = ? AND date = ?",
            (todo_id, dt)
        ).fetchone()
    return jsonify({"done": row["done"]})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
