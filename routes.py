from flask import render_template, jsonify, request
from datetime import datetime, timedelta
from database import get_db, get_week_dates


def register_routes(app):
    """Register all application routes"""

    @app.route("/")
    def index():
        conn = get_db()

        # Get week parameter from query string (defaults to current week)
        week_param = request.args.get("week")
        dates = get_week_dates(week_param)
        today = datetime.now().date()

        # Calculate previous and next week dates for navigation
        current_monday = dates[0]
        prev_monday = current_monday - timedelta(days=7)
        next_monday = current_monday + timedelta(days=7)

        # Get habits
        habits = conn.execute("SELECT * FROM habits ORDER BY order_num").fetchall()

        # Get completions for this week
        completions = {}
        for row in conn.execute(
            """SELECT date, habit_id, percentage
                                   FROM completions
                                   WHERE date BETWEEN ? AND ?""",
            (dates[0].isoformat(), dates[-1].isoformat()),
        ):
            completions[(row["date"], row["habit_id"])] = row["percentage"]

        # Calculate completion percentage
        total_possible = len(habits) * 7
        completed = sum(completions.values()) / 100 if completions else 0
        completion_pct = (
            int((completed / total_possible) * 100) if total_possible > 0 else 0
        )

        # Get energy audit for the appropriate date
        # Use today if it's within the viewed week, otherwise use the week's Sunday
        week_end = dates[-1]
        if dates[0] <= today <= week_end:
            energy_date = today
        else:
            energy_date = week_end

        energy = {}
        energy_row = conn.execute(
            "SELECT * FROM energy_audits WHERE date = ?", (energy_date.isoformat(),)
        ).fetchone()
        if energy_row:
            energy = dict(energy_row)

        # Get this week's reflection
        week_start = dates[0].isoformat()
        reflection = {}
        reflection_row = conn.execute(
            "SELECT * FROM reflections WHERE week_start = ?", (week_start,)
        ).fetchone()
        if reflection_row:
            reflection = dict(reflection_row)

        conn.close()

        return render_template(
            "index.html",
            habits=habits,
            dates=dates,
            today=today,
            completions=completions,
            completion_pct=completion_pct,
            completed=int(completed),
            total=total_possible,
            energy=energy,
            reflection=reflection,
            prev_week=prev_monday.isoformat(),
            next_week=next_monday.isoformat(),
            current_week=current_monday.isoformat(),
        )

    @app.route("/save_completion", methods=["POST"])
    def save_completion():
        data = request.json
        conn = get_db()

        conn.execute(
            """INSERT OR REPLACE INTO completions (date, habit_id, percentage)
                        VALUES (?, ?, ?)""",
            (data["date"], data["habitId"], data["percentage"]),
        )
        conn.commit()
        conn.close()

        return jsonify({"status": "ok"})

    @app.route("/save_energy", methods=["POST"])
    def save_energy():
        data = request.json
        date = data.get("date", datetime.now().date().isoformat())
        conn = get_db()

        # Get existing energy audit or create new
        existing = conn.execute(
            "SELECT * FROM energy_audits WHERE date = ?", (date,)
        ).fetchone()

        if existing:
            conn.execute(
                f"""UPDATE energy_audits
                            SET {data['dimension']} = ?
                            WHERE date = ?""",
                (data["value"], date),
            )
        else:
            conn.execute(
                f"""INSERT INTO energy_audits (date, {data['dimension']})
                            VALUES (?, ?)""",
                (date, data["value"]),
            )

        conn.commit()
        conn.close()

        return jsonify({"status": "ok"})

    @app.route("/save_reflection", methods=["POST"])
    def save_reflection():
        data = request.json
        week_start = data.get("week_start", get_week_dates()[0].isoformat())
        conn = get_db()

        # Get existing reflection or create new
        existing = conn.execute(
            "SELECT * FROM reflections WHERE week_start = ?", (week_start,)
        ).fetchone()

        if existing:
            conn.execute(
                f"""UPDATE reflections
                            SET {data['field']} = ?
                            WHERE week_start = ?""",
                (data["value"], week_start),
            )
        else:
            conn.execute(
                f"""INSERT INTO reflections (week_start, {data['field']})
                            VALUES (?, ?)""",
                (week_start, data["value"]),
            )

        conn.commit()
        conn.close()

        return jsonify({"status": "ok"})
