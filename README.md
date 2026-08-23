```text
─────────────────────────────────────

         🌿 LIFE-OS: WELLBEING DASHBOARD 🌿

─────────────────────────────────────

whoami

Project ...... Life-OS Wellbeing Dashboard
Track ........ MirAI School of Technology — AI Builder Track
Stack ........ Streamlit, Pandas, Google Gemini API
Innovation ... Shareable Accountability Link (st.query_params)
Author ....... Shanmugha Priya L

─────────────────────────────────────
```

## 📖 About

A "Life-OS" Streamlit dashboard that visualizes 14 days of screen time data and uses the
Gemini API as a personalized, brutal-but-fair productivity coach. Built as the final
capstone task combining Data Visualization, UI/UX Layout, API Integration, and Prompt
Engineering.

## ✨ Features

- **Synthetic 14-day dataset** (`screentime.csv`) across Social Media, Entertainment,
  Coding, and Education categories
- **Sidebar controls**: filter by day, set a custom daily screen time goal
- **KPI row**: total screen time, most-used app, and goal delta (color-inverted so going
  *over* goal correctly reads as bad)
- **Two visualizations**: a 14-day trend chart and a per-category breakdown for the
  selected day
- **AI Life Coach**: aggregates the day's data, sends it to Gemini with a detailed system
  prompt, and returns specific, real-world advice — not generic "use your phone less"
  platitudes. Severity-based rendering (`st.success` / `st.info` / `st.warning`) depending
  on how far over goal the day was.
- **Shareable Accountability Link**: writes the day's total screen time into the URL via
  `st.query_params`, so a friend can open the link and instantly see your stats

## 🚀 Live Demo

🔗 [Try it live](https://panda-life-os-wellbeing-dashboard-lkkncs5wyfattjvxvytt7p.streamlit.app)

## Run locally

1. Clone this repo and enter the folder
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # Mac/Linux
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Add your Gemini API key. Create `.streamlit/secrets.toml`:
   ```toml
   GEMINI_API_KEY = "PASTE_YOUR_DEPLOYED_STREAMLIT_URL_HERE"
   ```
   Get a free key at [Google AI Studio](https://aistudio.google.com/apikey).
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## Note
`.streamlit/secrets.toml` and `.env` are excluded via `.gitignore` and are **not** included
in this repo — you must supply your own API key to run it locally.
