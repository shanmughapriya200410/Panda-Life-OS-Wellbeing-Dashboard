import streamlit as st
import pandas as pd
from google import genai

# ------------------------------------------------------------------
# PAGE CONFIG + THEME (Dark Berry Panda, matching earlier assignments)
# ------------------------------------------------------------------
st.set_page_config(page_title="Life-OS 🌿", page_icon="🌿", layout="wide")

st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(160deg, #2b0918 0%, #4a0e28 50%, #1f0511 100%);
        color: #ffffff;
    }
    h1, h2, h3 {
        font-family: 'Trebuchet MS', sans-serif;
        color: #ffb6d9 !important;
        text-shadow: 2px 2px 4px #000000;
    }
    .stMarkdown, p, label { color: #f8f9fa !important; }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1f0511 0%, #2b0918 100%);
    }
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid #ff8fb1;
        border-radius: 14px;
        padding: 12px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🌿 Life-OS: Wellbeing Dashboard")
st.write("Your screen time, visualized — with an AI coach that actually tells you the truth.")

# ------------------------------------------------------------------
# PHASE 1: The Data Pipeline
# ------------------------------------------------------------------
df = pd.read_csv("screentime.csv")
df["Date"] = pd.to_datetime(df["Date"])

# ------------------------------------------------------------------
# PHASE 2: The Command Center UI — Sidebar Controls
# ------------------------------------------------------------------
st.sidebar.title("Dashboard Controls")

available_dates = sorted(df["Date"].dt.date.unique())
selected_date = st.sidebar.selectbox(
    "Select a day to review",
    available_dates,
    index=len(available_dates) - 1,  # default to most recent day
    format_func=lambda d: d.strftime("%A, %b %d")
)

daily_goal_minutes = st.sidebar.slider(
    "Daily Goal (max screen time, minutes)",
    min_value=60, max_value=600, value=240, step=15
)
st.sidebar.caption(f"That's about {daily_goal_minutes / 60:.1f} hours/day.")

# ------------------------------------------------------------------
# Filtered data for the selected day
# ------------------------------------------------------------------
day_df = df[df["Date"].dt.date == selected_date]
total_minutes_today = int(day_df["Minutes_Used"].sum())

if not day_df.empty:
    top_app_row = day_df.groupby("App_Name")["Minutes_Used"].sum().idxmax()
    top_app_minutes = int(day_df.groupby("App_Name")["Minutes_Used"].sum().max())
else:
    top_app_row, top_app_minutes = "—", 0

delta_minutes = total_minutes_today - daily_goal_minutes

# ------------------------------------------------------------------
# PHASE 2: The KPI Row
# ------------------------------------------------------------------
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Screen Time Today",
        f"{total_minutes_today // 60}h {total_minutes_today % 60}m"
    )

with col2:
    st.metric("Most Used App", top_app_row, f"{top_app_minutes} min")

with col3:
    st.metric(
        "Vs. Daily Goal",
        f"{daily_goal_minutes // 60}h {daily_goal_minutes % 60}m goal",
        delta=f"{delta_minutes:+d} min",
        delta_color="inverse"  # going OVER goal shows red, which is correct here
    )

# ------------------------------------------------------------------
# PHASE 2: The Visualizations (14-day trend)
# ------------------------------------------------------------------
st.subheader("📈 14-Day Screen Time Trend")

daily_totals = df.groupby(df["Date"].dt.date)["Minutes_Used"].sum()
st.bar_chart(daily_totals)

st.subheader("📊 Category Breakdown (Selected Day)")
if not day_df.empty:
    category_totals = day_df.groupby("Category")["Minutes_Used"].sum()
    st.bar_chart(category_totals)
else:
    st.info("No data recorded for this day.")

# ------------------------------------------------------------------
# PHASE 3: The AI Integration
# ------------------------------------------------------------------

@st.cache_resource
def get_client():
    return genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def build_data_summary(day_data, goal_minutes):
    """PHASE 3, Task 8: The Data Bridge — aggregates and converts to a clean string."""
    category_summary = day_data.groupby("Category")["Minutes_Used"].sum().to_string()
    app_summary = day_data.groupby("App_Name")["Minutes_Used"].sum().to_string()
    return (
        f"Category totals (minutes):\n{category_summary}\n\n"
        f"App totals (minutes):\n{app_summary}\n\n"
        f"Total screen time: {int(day_data['Minutes_Used'].sum())} minutes\n"
        f"User's daily goal: {goal_minutes} minutes"
    )


def get_coach_response(data_summary):
    """PHASE 3, Task 9: The System Prompt."""
    client = get_client()
    prompt = f"""You are a holistic life coach analyzing someone's daily screen time data.
Here is their data for the day:

{data_summary}

Give brutal-but-fair, specific feedback (3-5 sentences). Do NOT just say "use your phone less."
Instead, analyze which categories they overspent time on, and suggest specific real-world
physical replacements for that reclaimed time — e.g. if there's heavy Social Media usage,
suggest something concrete like a 20-minute walk, meal prepping, or calling a friend instead
of scrolling. Be encouraging but honest, like a coach who actually cares about results."""

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt
    )
    return response.text


st.subheader("🧠 Your AI Life Coach")

if st.button("Get Today's Coaching"):
    if day_df.empty:
        st.warning("No data for this day to analyze.")
    else:
        try:
            with st.spinner("Your coach is reviewing your day..."):
                summary = build_data_summary(day_df, daily_goal_minutes)
                coaching = get_coach_response(summary)

            # PHASE 3, Task 10: severity-based rendering
            if delta_minutes > 60:
                st.warning(coaching)
            elif delta_minutes > 0:
                st.info(coaching)
            else:
                st.success(coaching)
        except Exception:
            st.toast("The coaching engine is busy right now — please try again shortly.")

# ------------------------------------------------------------------
# PHASE 4: Innovation Deliverable — The "Shareable" Accountability Link
# ------------------------------------------------------------------
st.subheader("🔗 Accountability Link")

# Read any incoming shared stats from the URL
query_params = st.query_params
if "shared_total" in query_params and "shared_date" in query_params:
    st.info(
        f"👀 Someone shared their screen time with you: "
        f"**{query_params['shared_total']} minutes** on **{query_params['shared_date']}**."
    )

if st.button("Generate my shareable link for this day"):
    st.query_params["shared_total"] = str(total_minutes_today)
    st.query_params["shared_date"] = str(selected_date)
    st.success("Link updated! Copy the URL from your browser's address bar and send it to a friend.")