import streamlit as st
import pandas as pd
import json
import os
from datetime import date, datetime
import plotly.express as px
import plotly.graph_objects as go

# ── Config ──────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FitLog — Palash & Rashika",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_FILE = "workout_data.json"
USERS = ["Palash", "Rashika"]

MUSCLE_GROUPS = [
    "Chest", "Back", "Shoulders", "Biceps", "Triceps",
    "Forearms", "Core / Abs", "Quads", "Hamstrings",
    "Glutes", "Calves", "Full Body / Compound", "Cardio",
]

DEFAULT_EXERCISES = {
    "Chest":       ["Bench Press", "Incline Bench Press", "Decline Bench Press", "Dumbbell Flyes", "Cable Crossover", "Push-Ups", "Chest Dips"],
    "Back":        ["Deadlift", "Pull-Ups / Chin-Ups", "Barbell Row", "Seated Cable Row", "Lat Pulldown", "T-Bar Row", "Face Pulls", "Single-Arm DB Row"],
    "Shoulders":   ["Overhead Press", "Dumbbell Lateral Raise", "Front Raise", "Arnold Press", "Rear Delt Fly", "Upright Row", "Shrugs"],
    "Biceps":      ["Barbell Curl", "Dumbbell Curl", "Hammer Curl", "Preacher Curl", "Concentration Curl", "Cable Curl", "Incline DB Curl"],
    "Triceps":     ["Tricep Pushdown", "Skull Crushers", "Overhead Tricep Extension", "Close-Grip Bench Press", "Tricep Dips", "Diamond Push-Ups"],
    "Forearms":    ["Wrist Curl", "Reverse Wrist Curl", "Farmer's Walk", "Plate Pinch"],
    "Core / Abs":  ["Plank", "Crunches", "Leg Raises", "Russian Twist", "Cable Crunch", "Ab Rollout", "Hanging Knee Raise", "Bicycle Crunch"],
    "Quads":       ["Squat", "Leg Press", "Leg Extension", "Hack Squat", "Bulgarian Split Squat", "Front Squat", "Lunge"],
    "Hamstrings":  ["Romanian Deadlift", "Leg Curl", "Good Morning", "Glute-Ham Raise", "Sumo Deadlift"],
    "Glutes":      ["Hip Thrust", "Glute Bridge", "Cable Kickback", "Step-Ups", "Sumo Squat"],
    "Calves":      ["Standing Calf Raise", "Seated Calf Raise", "Donkey Calf Raise", "Box Jump"],
    "Full Body / Compound": ["Barbell Complex", "Kettlebell Swing", "Clean & Press", "Snatch", "Thruster"],
    "Cardio":      ["Running", "Cycling", "Jump Rope", "Rowing Machine", "Elliptical", "HIIT", "Stair Climber", "Swimming"],
}

UNIT_OPTIONS = ["kg", "lbs", "bodyweight"]

# ── Data helpers ─────────────────────────────────────────────────────────────
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"sessions": []}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def data_to_df(data):
    rows = []
    for session in data["sessions"]:
        for ex in session.get("exercises", []):
            for s in ex.get("sets", []):
                rows.append({
                    "date":        session["date"],
                    "user":        session["user"],
                    "muscle_group": ex["muscle_group"],
                    "exercise":    ex["exercise"],
                    "variation":   ex.get("variation", ""),
                    "set_no":      s["set_no"],
                    "reps":        s.get("reps"),
                    "weight":      s.get("weight"),
                    "unit":        s.get("unit", "kg"),
                    "duration_min": s.get("duration_min"),
                    "notes":       s.get("notes", ""),
                    "session_notes": session.get("notes", ""),
                })
    if rows:
        df = pd.DataFrame(rows)
        df["date"] = pd.to_datetime(df["date"])
        return df
    return pd.DataFrame()


# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

h1, h2, h3 { font-family: 'Syne', sans-serif !important; }

.stApp { background: #0d0d0f; color: #e8e6e1; }

.block-container { padding-top: 2rem; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #111114 !important;
    border-right: 1px solid #222;
}

/* User badge */
.user-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-family: 'Syne', sans-serif;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.badge-palash  { background: #1a2f1a; color: #4ade80; border: 1px solid #4ade80; }
.badge-rashika { background: #2a1a2a; color: #e879f9; border: 1px solid #e879f9; }

/* Metric cards */
.metric-card {
    background: #16161a;
    border: 1px solid #2a2a2e;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 12px;
}
.metric-label { font-size: 11px; letter-spacing: 0.1em; text-transform: uppercase; color: #666; margin-bottom: 4px; }
.metric-value { font-family: 'Syne', sans-serif; font-size: 28px; font-weight: 800; color: #e8e6e1; }

/* Set row */
.set-row {
    background: #16161a;
    border: 1px solid #222;
    border-radius: 8px;
    padding: 10px 16px;
    margin-bottom: 6px;
}

/* Accent colors */
.accent-green { color: #4ade80; }
.accent-pink  { color: #e879f9; }

/* Divider */
hr { border-color: #222 !important; }

/* Expander */
details summary { font-family: 'Syne', sans-serif; font-weight: 700; }

/* Tabs */
button[data-baseweb="tab"] { font-family: 'Syne', sans-serif !important; font-weight: 700 !important; }

/* Selectbox & inputs dark */
.stSelectbox > div > div, .stTextInput > div > div > input, .stNumberInput > div > div > input {
    background: #16161a !important;
    border-color: #2a2a2e !important;
    color: #e8e6e1 !important;
}

/* Success / info */
.stSuccess { background: #0d1f0d !important; }
.stInfo    { background: #0d131f !important; }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏋️ FitLog")
    st.markdown("*Palash & Rashika*")
    st.divider()

    page = st.radio(
        "Navigate",
        ["📝 Log Workout", "📊 Dashboard", "📋 History", "📤 Export"],
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("Data saved locally as `workout_data.json`")


data = load_data()


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 1 — LOG WORKOUT
# ════════════════════════════════════════════════════════════════════════════════
if page == "📝 Log Workout":

    st.markdown("# Log Workout")

    col_user, col_date = st.columns([1, 1])
    with col_user:
        user = st.selectbox("Who's logging?", USERS)
    with col_date:
        workout_date = st.date_input("Date", value=date.today())

    badge_class = "badge-palash" if user == "Palash" else "badge-rashika"
    st.markdown(f'<span class="user-badge {badge_class}">{user}</span>', unsafe_allow_html=True)

    session_notes = st.text_input("Session notes (optional)", placeholder="e.g. Pull day, felt strong today…")

    st.divider()

    # ── Exercises ────────────────────────────────────────────────────────────
    if "exercises" not in st.session_state:
        st.session_state.exercises = []

    def add_exercise():
        st.session_state.exercises.append({
            "muscle_group": MUSCLE_GROUPS[0],
            "exercise": "",
            "variation": "",
            "sets": [],
        })

    if st.button("＋ Add Exercise", use_container_width=True):
        add_exercise()

    for i, ex in enumerate(st.session_state.exercises):
        with st.expander(f"Exercise {i+1}: {ex['exercise'] or '(unnamed)'}", expanded=True):

            c1, c2, c3 = st.columns([1.2, 1.5, 1.2])
            with c1:
                mg = st.selectbox("Muscle Group", MUSCLE_GROUPS, key=f"mg_{i}",
                                  index=MUSCLE_GROUPS.index(ex["muscle_group"]))
                st.session_state.exercises[i]["muscle_group"] = mg

            with c2:
                exercise_options = DEFAULT_EXERCISES.get(mg, []) + ["Custom…"]
                prev_ex = ex["exercise"] if ex["exercise"] in exercise_options else "Custom…"
                chosen = st.selectbox("Exercise", exercise_options, key=f"ex_{i}",
                                      index=exercise_options.index(prev_ex) if prev_ex in exercise_options else len(exercise_options)-1)
                if chosen == "Custom…":
                    chosen = st.text_input("Enter exercise name", key=f"custom_ex_{i}", value="" if ex["exercise"] in exercise_options else ex["exercise"])
                st.session_state.exercises[i]["exercise"] = chosen

            with c3:
                variation = st.text_input("Variation / Notes", key=f"var_{i}",
                                          value=ex.get("variation", ""),
                                          placeholder="e.g. Wide grip, Paused…")
                st.session_state.exercises[i]["variation"] = variation

            st.markdown("**Sets**")

            is_cardio = mg == "Cardio"

            # Existing sets
            sets = ex.get("sets", [])
            updated_sets = []
            for j, s in enumerate(sets):
                sc1, sc2, sc3, sc4, sc5 = st.columns([0.4, 0.8, 0.8, 0.8, 0.5])
                with sc1:
                    st.markdown(f"<div style='padding-top:32px;color:#666;font-size:12px'>Set {j+1}</div>", unsafe_allow_html=True)
                with sc2:
                    if is_cardio:
                        dur = st.number_input("Duration (min)", min_value=0.0, step=0.5, key=f"dur_{i}_{j}",
                                              value=float(s.get("duration_min") or 0))
                        s["duration_min"] = dur
                    else:
                        reps = st.number_input("Reps", min_value=0, step=1, key=f"reps_{i}_{j}",
                                               value=int(s.get("reps") or 0))
                        s["reps"] = reps
                with sc3:
                    if not is_cardio:
                        wt = st.number_input("Weight", min_value=0.0, step=0.5, key=f"wt_{i}_{j}",
                                             value=float(s.get("weight") or 0))
                        s["weight"] = wt
                    else:
                        st.empty()
                with sc4:
                    unit = st.selectbox("Unit", UNIT_OPTIONS, key=f"unit_{i}_{j}",
                                        index=UNIT_OPTIONS.index(s.get("unit", "kg")))
                    s["unit"] = unit
                with sc5:
                    notes = st.text_input("Note", key=f"snote_{i}_{j}", value=s.get("notes", ""),
                                          placeholder="e.g. RPE 8")
                    s["notes"] = notes
                updated_sets.append(s)

            st.session_state.exercises[i]["sets"] = updated_sets

            btn_c1, btn_c2 = st.columns([1, 4])
            with btn_c1:
                if st.button("＋ Set", key=f"addset_{i}"):
                    new_set = {"set_no": len(sets) + 1, "reps": 0, "weight": 0.0, "unit": "kg",
                               "duration_min": 0.0, "notes": ""}
                    st.session_state.exercises[i]["sets"].append(new_set)
                    st.rerun()
            with btn_c2:
                if st.button("🗑 Remove Exercise", key=f"rmex_{i}"):
                    st.session_state.exercises.pop(i)
                    st.rerun()

    st.divider()

    if st.button("💾 Save Session", type="primary", use_container_width=True):
        if not st.session_state.exercises:
            st.warning("Add at least one exercise before saving.")
        else:
            # Re-number sets
            for ex in st.session_state.exercises:
                for j, s in enumerate(ex["sets"]):
                    s["set_no"] = j + 1

            session = {
                "id":        datetime.now().isoformat(),
                "date":      str(workout_date),
                "user":      user,
                "notes":     session_notes,
                "exercises": st.session_state.exercises,
            }
            data["sessions"].append(session)
            save_data(data)
            st.success(f"✅ Session saved for {user} on {workout_date}!")
            st.session_state.exercises = []
            st.rerun()


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 2 — DASHBOARD
# ════════════════════════════════════════════════════════════════════════════════
elif page == "📊 Dashboard":

    st.markdown("# Dashboard")

    df = data_to_df(data)
    if df.empty:
        st.info("No workouts logged yet. Head to **Log Workout** to get started!")
        st.stop()

    # ── Filters ──────────────────────────────────────────────────────────────
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        user_filter = st.multiselect("User", USERS, default=USERS)
    with fc2:
        min_d, max_d = df["date"].min().date(), df["date"].max().date()
        date_range = st.date_input("Date range", value=(min_d, max_d))
    with fc3:
        mg_filter = st.multiselect("Muscle Group", sorted(df["muscle_group"].unique()), default=[])

    mask = df["user"].isin(user_filter)
    if len(date_range) == 2:
        mask &= (df["date"].dt.date >= date_range[0]) & (df["date"].dt.date <= date_range[1])
    if mg_filter:
        mask &= df["muscle_group"].isin(mg_filter)
    fdf = df[mask]

    st.divider()

    # ── Top metrics ───────────────────────────────────────────────────────────
    sessions_count = len(data["sessions"])
    palash_sessions = sum(1 for s in data["sessions"] if s["user"] == "Palash")
    rashika_sessions = sum(1 for s in data["sessions"] if s["user"] == "Rashika")
    total_sets = len(fdf)

    m1, m2, m3, m4 = st.columns(4)
    def metric_card(col, label, value, color=""):
        col.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value" style="color:{color or '#e8e6e1'}">{value}</div>
        </div>""", unsafe_allow_html=True)

    metric_card(m1, "Total Sessions", sessions_count)
    metric_card(m2, "Palash Sessions", palash_sessions, "#4ade80")
    metric_card(m3, "Rashika Sessions", rashika_sessions, "#e879f9")
    metric_card(m4, "Total Sets Logged", total_sets)

    st.divider()

    # ── Charts ────────────────────────────────────────────────────────────────
    ch1, ch2 = st.columns(2)

    with ch1:
        st.markdown("### Workouts Over Time")
        sess_df = pd.DataFrame([
            {"date": pd.to_datetime(s["date"]), "user": s["user"]}
            for s in data["sessions"]
        ])
        sess_df["week"] = sess_df["date"].dt.to_period("W").apply(lambda r: r.start_time)
        weekly = sess_df.groupby(["week", "user"]).size().reset_index(name="count")
        color_map = {"Palash": "#4ade80", "Rashika": "#e879f9"}
        fig = px.bar(weekly, x="week", y="count", color="user",
                     color_discrete_map=color_map, barmode="group",
                     template="plotly_dark")
        fig.update_layout(paper_bgcolor="#0d0d0f", plot_bgcolor="#0d0d0f",
                          legend_title="", margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig, use_container_width=True)

    with ch2:
        st.markdown("### Volume by Muscle Group")
        if not fdf.empty and "weight" in fdf.columns:
            vol = fdf[fdf["weight"].notna()].copy()
            vol["volume"] = vol["weight"] * vol["reps"].fillna(1)
            mg_vol = vol.groupby(["muscle_group", "user"])["volume"].sum().reset_index()
            fig2 = px.bar(mg_vol, x="muscle_group", y="volume", color="user",
                          color_discrete_map=color_map, barmode="group",
                          template="plotly_dark")
            fig2.update_layout(paper_bgcolor="#0d0d0f", plot_bgcolor="#0d0d0f",
                               xaxis_tickangle=-35, legend_title="",
                               margin=dict(l=0,r=0,t=10,b=0))
            st.plotly_chart(fig2, use_container_width=True)

    # ── Strength progression ──────────────────────────────────────────────────
    st.markdown("### Strength Progression")
    non_cardio = fdf[fdf["weight"].notna() & fdf["weight"] > 0]
    if not non_cardio.empty:
        prog_ex = st.selectbox("Select exercise", sorted(non_cardio["exercise"].unique()))
        prog_df = non_cardio[non_cardio["exercise"] == prog_ex].copy()
        max_wt = prog_df.groupby(["date", "user"])["weight"].max().reset_index()
        fig3 = px.line(max_wt, x="date", y="weight", color="user",
                       color_discrete_map=color_map, markers=True,
                       template="plotly_dark")
        fig3.update_layout(paper_bgcolor="#0d0d0f", plot_bgcolor="#0d0d0f",
                           legend_title="", margin=dict(l=0,r=0,t=10,b=0),
                           yaxis_title="Max Weight")
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.caption("No weight data yet.")


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 3 — HISTORY
# ════════════════════════════════════════════════════════════════════════════════
elif page == "📋 History":

    st.markdown("# Session History")

    if not data["sessions"]:
        st.info("No sessions logged yet.")
        st.stop()

    hc1, hc2 = st.columns(2)
    with hc1:
        hist_user = st.selectbox("Filter by user", ["All"] + USERS)
    with hc2:
        sort_order = st.radio("Sort", ["Newest first", "Oldest first"], horizontal=True)

    sessions = data["sessions"].copy()
    if hist_user != "All":
        sessions = [s for s in sessions if s["user"] == hist_user]
    sessions = sorted(sessions, key=lambda s: s["date"], reverse=(sort_order == "Newest first"))

    for session in sessions:
        badge_class = "badge-palash" if session["user"] == "Palash" else "badge-rashika"
        ex_count = len(session.get("exercises", []))
        set_count = sum(len(e.get("sets", [])) for e in session.get("exercises", []))

        with st.expander(
            f"📅 {session['date']}  ·  {session['user']}  ·  {ex_count} exercises  ·  {set_count} sets"
        ):
            st.markdown(f'<span class="user-badge {badge_class}">{session["user"]}</span>', unsafe_allow_html=True)
            if session.get("notes"):
                st.caption(f"🗒 {session['notes']}")

            for ex in session.get("exercises", []):
                st.markdown(f"**{ex['exercise']}** — *{ex['muscle_group']}*"
                            + (f" · {ex['variation']}" if ex.get("variation") else ""))
                sets = ex.get("sets", [])
                if sets:
                    rows = []
                    for s in sets:
                        if ex["muscle_group"] == "Cardio":
                            rows.append({"Set": s["set_no"], "Duration (min)": s.get("duration_min", "—"),
                                         "Unit": s.get("unit",""), "Note": s.get("notes","")})
                        else:
                            rows.append({"Set": s["set_no"], "Reps": s.get("reps","—"),
                                         "Weight": s.get("weight","—"), "Unit": s.get("unit","kg"),
                                         "Note": s.get("notes","")})
                    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
                st.markdown("---")

            # Delete button
            if st.button("🗑 Delete this session", key=f"del_{session['id']}"):
                data["sessions"] = [s for s in data["sessions"] if s["id"] != session["id"]]
                save_data(data)
                st.success("Session deleted.")
                st.rerun()


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 4 — EXPORT
# ════════════════════════════════════════════════════════════════════════════════
elif page == "📤 Export":

    st.markdown("# Export Data")
    df = data_to_df(data)

    if df.empty:
        st.info("No data to export yet.")
        st.stop()

    exp_user = st.selectbox("Export for", ["Both"] + USERS)
    if exp_user != "Both":
        df = df[df["user"] == exp_user]

    st.dataframe(df, use_container_width=True)

    col_csv, col_json = st.columns(2)
    with col_csv:
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download CSV", csv, "fitlog_export.csv", "text/csv",
                           use_container_width=True)
    with col_json:
        raw_json = json.dumps(data, indent=2).encode("utf-8")
        st.download_button("⬇️ Download Full JSON", raw_json, "fitlog_full.json",
                           "application/json", use_container_width=True)
