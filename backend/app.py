import os
import json
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = None
if OPENAI_API_KEY:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception:
        client = None

SAMPLE_CSV_PATH = os.path.join(os.path.dirname(__file__), "sample_data.csv")
REQUIRED_COLS = {"date", "steps", "heart_rate", "sleep_hours", "calories_burned"}


def compute_stats(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    stats = {
        "days_recorded": int(len(df)),
        "avg_steps": round(float(df["steps"].mean()), 1),
        "avg_heart_rate": round(float(df["heart_rate"].mean()), 1),
        "avg_sleep_hours": round(float(df["sleep_hours"].mean()), 1),
        "avg_calories": round(float(df["calories_burned"].mean()), 1),
        "max_heart_rate": int(df["heart_rate"].max()),
        "min_heart_rate": int(df["heart_rate"].min()),
        "step_goal_days": int((df["steps"] >= 8000).sum()),
        "low_sleep_days": int((df["sleep_hours"] < 6).sum()),
        "high_hr_days": int((df["heart_rate"] > 100).sum()),
    }

    n = len(df)
    window = max(1, n // 3)
    sleep_trend = "improving" if df["sleep_hours"].iloc[-window:].mean() > df["sleep_hours"].iloc[:window].mean() else "declining"
    steps_trend = "improving" if df["steps"].iloc[-window:].mean() > df["steps"].iloc[:window].mean() else "declining"
    stats["sleep_trend"] = sleep_trend
    stats["steps_trend"] = steps_trend

    hr_mean = df["heart_rate"].mean()
    hr_std = df["heart_rate"].std() if n > 1 else 0
    anomalies = df[df["heart_rate"] > hr_mean + 2 * hr_std] if hr_std > 0 else df.iloc[0:0]
    stats["anomaly_days"] = anomalies["date"].dt.strftime("%Y-%m-%d").tolist()

    chart_data = {
        "dates": df["date"].dt.strftime("%Y-%m-%d").tolist(),
        "steps": df["steps"].tolist(),
        "heart_rate": df["heart_rate"].tolist(),
        "sleep_hours": df["sleep_hours"].tolist(),
        "calories_burned": df["calories_burned"].tolist(),
    }

    return stats, chart_data


def template_narrative(stats):
    lines = []
    lines.append(
        f"Over the last {stats['days_recorded']} days, your average heart rate was "
        f"{stats['avg_heart_rate']} bpm and you slept an average of {stats['avg_sleep_hours']} hours per night."
    )

    if stats["low_sleep_days"] > 0:
        lines.append(
            f"You had {stats['low_sleep_days']} day(s) with less than 6 hours of sleep, "
            "which can affect recovery, mood, and metabolic health."
        )
    else:
        lines.append("Your sleep duration stayed within a healthy range throughout the period.")

    if stats["step_goal_days"] >= stats["days_recorded"] / 2:
        lines.append(
            f"You reached the 8,000-step goal on {stats['step_goal_days']} out of "
            f"{stats['days_recorded']} days — solid activity consistency."
        )
    else:
        lines.append(
            f"You reached the 8,000-step goal on only {stats['step_goal_days']} out of "
            f"{stats['days_recorded']} days. Try short walks after meals to close the gap."
        )

    if stats["high_hr_days"] > 0:
        lines.append(
            f"Elevated heart rate (>100 bpm) was recorded on {stats['high_hr_days']} day(s). "
            "This may reflect stress, poor sleep, or overexertion and is worth monitoring."
        )

    if stats["anomaly_days"]:
        lines.append(
            f"Unusual heart rate spikes were detected on: {', '.join(stats['anomaly_days'])}. "
            "Consider reviewing activity or stress levels on these dates."
        )

    lines.append(
        f"Your sleep trend is {stats['sleep_trend']} and your activity trend is {stats['steps_trend']} "
        "compared to the start of this period."
    )

    return " ".join(lines)


def generate_ai_narrative(stats):
    """Uses OpenAI GPT if an API key is configured, otherwise falls back
    to a deterministic template-based narrative generator."""
    if client is None:
        return template_narrative(stats)

    prompt = (
        "You are a friendly health-coach AI. Based on the following wearable "
        "device statistics (JSON), write a short, personalized health insight "
        "paragraph (100-150 words) with 2-3 concrete, actionable recommendations. "
        "Statistics: " + json.dumps(stats)
    )

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return template_narrative(stats) + f" (Fallback narrative used — AI call failed: {e})"


def risk_flags(stats):
    flags = []
    if stats["avg_sleep_hours"] < 6:
        flags.append({"level": "warning", "message": "Average sleep is below the recommended 7 hours."})
    if stats["high_hr_days"] > 3:
        flags.append({"level": "danger", "message": "Frequent elevated heart-rate days detected."})
    if stats["step_goal_days"] < stats["days_recorded"] / 3:
        flags.append({"level": "warning", "message": "Low physical activity across most days."})
    if not flags:
        flags.append({"level": "success", "message": "No major health-risk patterns detected."})
    return flags


@app.route("/api/sample", methods=["GET"])
def get_sample():
    df = pd.read_csv(SAMPLE_CSV_PATH)
    return jsonify(df.to_dict(orient="records"))


@app.route("/api/analyze", methods=["POST"])
def analyze():
    try:
        if "file" in request.files and request.files["file"].filename:
            df = pd.read_csv(request.files["file"])
        else:
            data = request.get_json(silent=True)
            if not data:
                return jsonify({"error": "No file or JSON data provided"}), 400
            df = pd.DataFrame(data)

        if not REQUIRED_COLS.issubset(set(df.columns)):
            return jsonify({"error": f"CSV must contain columns: {sorted(REQUIRED_COLS)}"}), 400

        stats, chart_data = compute_stats(df)
        narrative = generate_ai_narrative(stats)
        flags = risk_flags(stats)

        return jsonify({
            "stats": stats,
            "chart_data": chart_data,
            "narrative": narrative,
            "flags": flags,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
