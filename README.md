# 🏋️ FitLog — Palash & Rashika

A personal workout logging app built with Streamlit.

## Setup

```bash
cd workout_logger
pip install -r requirements.txt
streamlit run app.py
```

The app opens at **http://localhost:8501**

## Features

| Page | What it does |
|------|-------------|
| 📝 Log Workout | Add exercises, sets, reps, weights per user |
| 📊 Dashboard | Weekly volume charts, strength progression graphs |
| 📋 History | Browse & delete past sessions |
| 📤 Export | Download all data as CSV or JSON |

## Data
All sessions saved locally in `workout_data.json` (same folder).
Back it up or commit it to git to keep your history.

## Extend
- Add new exercises by editing `DEFAULT_EXERCISES` in `app.py`
- Add more users by editing `USERS = ["Palash", "Rashika"]`
