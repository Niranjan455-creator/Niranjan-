# Sample Input → Output

## Input CSV Row

```csv
2026-07-01,1250,118,3.2,145.6
```

This row is from the sample data in `wearable-health-analyzer/backend/sample_data.csv` and contains: date, steps, heart rate, sleep hours, and calories burned.

## Output JSON Response

```json
{
  "stats": {
    "days_recorded": 30,
    "avg_steps": 1260.7,
    "avg_heart_rate": 123.3,
    "avg_sleep_hours": 3.1,
    "avg_calories": 159.6,
    "max_heart_rate": 152,
    "min_heart_rate": 108,
    "step_goal_days": 0,
    "low_sleep_days": 30,
    "high_hr_days": 30,
    "sleep_trend": "improving",
    "steps_trend": "improving",
    "anomaly_days": ["2026-07-02", "2026-07-04", "2026-07-05", "2026-07-07", "2026-07-10", "2026-07-14", "2026-07-17", "2026-07-19", "2026-07-20", "2026-07-22"]
  },
  "chart_data": {
    "dates": ["2026-07-01", "2026-07-02", "2026-07-03", "2026-07-04", "2026-07-05", "2026-07-06", "2026-07-07", "2026-07-08", "2026-07-09", "2026-07-10", "2026-07-11", "2026-07-12", "2026-07-13", "2026-07-14", "2026-07-15", "2026-07-16", "2026-07-17", "2026-07-18", "2026-07-19", "2026-07-20", "2026-07-21", "2026-07-22", "2026-07-23", "2026-07-24", "2026-07-25", "2026-07-26", "2026-07-27", "2026-07-28", "2026-07-29", "2026-07-30"],
    "steps": [1250, 980, 1850, 1420, 890, 1765, 1540, 1125, 1930, 860, 1680, 1450, 1325, 910, 1745, 1560, 1020, 1810, 940, 1735, 1350, 1620, 1180, 1900, 1025, 1580, 1295, 1765, 1495, 1650],
    "heart_rate": [118, 122, 115, 126, 130, 119, 124, 117, 128, 132, 120, 123, 116, 129, 121, 125, 127, 118, 131, 122, 118, 124, 119, 127, 120, 116, 123, 125, 118, 121],
    "sleep_hours": [3.2, 2.8, 3.6, 2.9, 2.4, 3.5, 3.1, 2.7, 3.8, 2.3, 3.4, 3.0, 3.7, 2.5, 3.3, 3.0, 2.6, 3.8, 2.4, 3.2, 3.5, 3.1, 3.2, 3.7, 2.9, 3.4, 3.0, 3.5, 3.3, 3.6],
    "calories_burned": [145.6, 138.4, 182.7, 165.3, 132.5, 174.8, 168.2, 149.6, 189.3, 128.4, 176.9, 169.1, 160.4, 135.8, 178.6, 171.5, 141.2, 184.6, 133.9, 179.2, 168.8, 172.0, 155.1, 186.2, 144.7, 170.5, 162.3, 178.9, 171.2, 180.1]
  },
  "narrative": "Over the last 30 days, your average heart rate was 123.3 bpm and you slept an average of 3.1 hours per night. You had 30 day(s) with less than 6 hours of sleep, which can affect recovery, mood, and metabolic health. You reached the 8,000-step goal on only 0 out of 30 days. Try short walks after meals to close the gap. Elevated heart rate (>100 bpm) was recorded on 30 day(s). This may reflect stress, poor sleep, or overexertion and is worth monitoring. Your sleep trend is improving and your activity trend is improving compared to the start of this period.",
  "flags": [
    {"level": "warning", "message": "Average sleep is below the recommended 7 hours."},
    {"level": "danger", "message": "Frequent elevated heart-rate days detected."},
    {"level": "warning", "message": "Low physical activity across most days."}
  ]
}
```
