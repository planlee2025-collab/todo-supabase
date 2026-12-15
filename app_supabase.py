import os
from datetime import date, timedelta
from flask import Flask, jsonify, request, render_template
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])

CATEGORIES = ["AI교육", "취업준비", "면접준비", "자격증", "집안일", "운동", "기타"]
PRIORITIES = ["높음", "중간", "낮음"]


@app.route("/")
def index():
    return render_template("index.html", categories=CATEGORIES, priorities=PRIORITIES)


@app.route("/api/week")
def get_week():
    week_start_str = request.args.get("week_start")
    ws = date.fromisoformat(week_start_str)
    week_dates = [(ws + timedelta(days=i)).isoformat() for i in range(7)]

    todos = (supabase.table("todos")
             .select("*")
             .order("category")
             .order("id")
             .execute().data)

    comps = (supabase.table("completions")
             .select("todo_id, date, done")
             .gte("date", week_dates[0])
             .lte("date", week_dates[-1])
             .execute().data)

    comp_map = {(c["todo_id"], c["date"]): c["done"] for c in comps}

    result = []
    for t in todos:
        t["completions"] = {dt: (1 if comp_map.get((t["id"], dt)) else 0) for dt in week_dates}
        result.append(t)
    return jsonify(result)


@app.route("/api/todos", methods=["POST"])
def create_todo():
    data = request.get_json()
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "제목을 입력하세요"}), 400
    row = supabase.table("todos").insert({
        "title": title,
        "priority": data.get("priority", "중간"),
        "category": data.get("category", "기타"),
    }).execute().data[0]
    return jsonify(row), 201


@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    res = supabase.table("todos").delete().eq("id", todo_id).execute()
    if not res.data:
        return jsonify({"error": "없는 항목입니다"}), 404
    return jsonify({"message": "삭제됐습니다"})


@app.route("/api/toggle", methods=["POST"])
def toggle():
    data = request.get_json()
    todo_id = data["todo_id"]
    dt = data["date"]

    existing = (supabase.table("completions")
                .select("id, done")
                .eq("todo_id", todo_id)
                .eq("date", dt)
                .execute().data)

    if existing:
        new_done = not existing[0]["done"]
        supabase.table("completions").update({"done": new_done}).eq("id", existing[0]["id"]).execute()
    else:
        new_done = True
        supabase.table("completions").insert({"todo_id": todo_id, "date": dt, "done": True}).execute()

    return jsonify({"done": 1 if new_done else 0})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
