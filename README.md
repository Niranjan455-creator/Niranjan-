# VitalSense — AI-Powered Wearable Health Data Analyzer

A mini project that simulates a smart-wearable companion app. It takes daily
health metrics (steps, heart rate, sleep hours, calories burned), analyzes
trends/anomalies with Python, and uses a Generative AI model (OpenAI GPT, with
a rule-based fallback) to produce a personalized, natural-language health
insight — just like a real fitness-tracker "AI coach" feature.

## Project Structure
```
wearable-health-analyzer/
├── backend/
│   ├── app.py              # Flask API: stats engine + GenAI narrative generator
│   ├── requirements.txt
│   ├── sample_data.csv     # 30-day synthetic wearable dataset
│   └── .env.example        # copy to .env and add your OpenAI key (optional)
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
└── README.md
```

## Features
- Upload your own CSV of wearable data, or use the built-in sample dataset
- Computes averages, trend direction (sleep/steps improving or declining),
  step-goal achievement, and heart-rate anomaly detection (>2 std dev)
- Generates a personalized health narrative using OpenAI's GPT model
  (falls back to a deterministic template generator if no API key is set,
  so the app works fully offline too)
- Risk flags (success / warning / danger) based on thresholds
- Interactive dashboard with Chart.js visualizations (heart rate, steps,
  sleep, calories)

## Dataset format (CSV columns required)
```
date,steps,heart_rate,sleep_hours,calories_burned
2026-06-01,3824,63,7.5,227.4
...
```

## Setup

### Backend
```
cd backend
python -m venv venv
venv\Scripts\activate          (Windows)
source venv/bin/activate       (Mac/Linux)
pip install -r requirements.txt
copy .env.example .env         (optional, add OPENAI_API_KEY to enable GPT)
python app.py
```
Backend runs on http://127.0.0.1:5000

### Frontend
Open `frontend/index.html` directly in a browser (or serve it with
VS Code's "Live Server" extension). Make sure the backend is running first.

## API Endpoints
| Method | Route          | Description                          |
|--------|----------------|---------------------------------------|
| GET    | /api/sample    | Returns the sample dataset as JSON    |
| POST   | /api/analyze   | Accepts CSV file or JSON, returns insights |

## Sample Output
```json
{
  "stats": {
    "days_recorded": 30,
    "avg_heart_rate": 80.4,
    "avg_sleep_hours": 6.5,
    "step_goal_days": 13,
    "high_hr_days": 2,
    "anomaly_days": ["2026-06-11", "2026-06-23"]
  },
  "narrative": "Over the last 30 days, your average heart rate was 80.4 bpm...",
  "flags": [
    {"level": "warning", "message": "Average sleep is below the recommended 7 hours."}
  ]
}
```

## Tools & GenAI Models Used
- Backend: Python, Flask, Pandas
- GenAI: OpenAI GPT (gpt-4o-mini) for narrative generation, with a rule-based
  fallback engine
- Frontend: HTML5, CSS3, Vanilla JS, Chart.js

## Ethical Considerations
This is an educational prototype and **not a medical diagnostic tool**.
AI-generated health narratives should not replace professional medical advice.

## Author
Mini Project — Generative AI in Biomedical Engineering
