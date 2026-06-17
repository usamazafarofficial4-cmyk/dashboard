import streamlit as st    # Web app framework — renders UI in the browser
import pandas as pd       # Data manipulation and DataFrame operations
import ast                # ast.literal_eval safely parses JSON-like strings in CSV columns
import seaborn as sns     # Statistical plotting library (built on matplotlib)
import matplotlib.pyplot as plt  # Core plotting library

# Import helper functions from the other two project files
from filters import render_filters, LANGUAGE_NAMES  # Sidebar filter UI + logic
from charts  import render_all_charts               # All 12 chart rendering functions

# =============================================================================
# THEME COLOURS
# Defined as hex strings and reused across charts, CSS, and metrics
# to keep the entire app visually consistent.
# =============================================================================
LIGHT_BROWN  = "#C8A882"   # Warm tan — used for bars, scatter points
SAGE_GREEN   = "#7D9B76"   # Muted green — primary accent / above-median highlights
CREAM        = "#FAF3E8"   # Off-white — chart backgrounds
DARK_BROWN   = "#5C3D2E"   # Deep brown — axis labels, titles, text
MUTED_GOLD   = "#D4A857"   # Golden yellow — budget/vote histograms
CARD_BG      = "#F5ECD7"   # Light parchment — metric card backgrounds
BORDER_COLOR = "#D4B896"   # Border lines for cards and axes

# Apply the warm theme globally to ALL seaborn/matplotlib charts
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    "figure.facecolor": CREAM,          # Chart canvas background colour
    "axes.facecolor": "#F0E6D0",        # Plot area background colour
    "axes.edgecolor": BORDER_COLOR,     # Border around each plot
    "axes.labelcolor": DARK_BROWN,      # X/Y axis label colour
    "xtick.color": DARK_BROWN,          # X-axis tick colour
    "ytick.color": DARK_BROWN,          # Y-axis tick colour
    "text.color": DARK_BROWN,           # All other text colour
    "grid.color": "#E2D5C0",            # Gridline colour
    "grid.linewidth": 0.6,              # Thin gridlines — less visual noise
    "font.family": "serif",             # Serif font for a classic editorial feel
    "axes.titleweight": "bold",         # Bold chart titles
    "axes.titlecolor": DARK_BROWN,
    "axes.titlesize": 11,               # Consistent title size across all charts
})

# =============================================================================
# PAGE CONFIGURATION
# Must be the FIRST Streamlit call in the script.
# layout="wide" uses the full browser width instead of a narrow centred column.
# =============================================================================
st.set_page_config(page_title="🎬 Movie Analytics Dashboard", layout="wide")

# =============================================================================
# CUSTOM CSS
# Injected as raw HTML — overrides Streamlit's default styling.
# Targets:
#   .dashboard-header  → gradient banner at the top of the page
#   metric-container   → the 6 KPI cards
#   stSidebar          → entire left sidebar (background, fonts, button colours)
#   stDownloadButton   → download buttons below each chart
# =============================================================================
st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Lato:wght@300;400;600;700&display=swap');

  html, body, [class*="css"] {{ font-family: 'Lato', sans-serif; }}

  .dashboard-header {{
      background: linear-gradient(135deg, {DARK_BROWN} 0%, {SAGE_GREEN} 100%);
      border-radius: 14px; padding: 28px 36px; margin-bottom: 20px;
      box-shadow: 0 4px 18px rgba(92,61,46,0.18);
  }}
  .dashboard-header h1 {{
      font-family: 'Playfair Display', serif; font-size: 2.2rem;
      color: {CREAM}; margin: 0 0 6px 0;
  }}
  .dashboard-header p {{ color: #f0e6d0cc; font-size: 0.95rem; margin: 0; }}

  /* KPI metric cards */
  [data-testid="metric-container"] {{
      background: {CARD_BG}; border: 1px solid {BORDER_COLOR};
      border-radius: 10px; padding: 18px 20px; min-height: 100px;
      display: flex; flex-direction: column; justify-content: center;
      box-shadow: 0 2px 8px rgba(92,61,46,0.08);
  }}
  [data-testid="metric-container"] label {{
      font-weight: 700; color: {SAGE_GREEN} !important;
      font-size: 0.82rem; letter-spacing: 0.05em; text-transform: uppercase;
  }}
  [data-testid="metric-container"] [data-testid="stMetricValue"] {{
      font-family: 'Playfair Display', serif;
      font-size: 1.7rem !important; color: {DARK_BROWN} !important;
  }}

  /* Sidebar background gradient */
  section[data-testid="stSidebar"] {{
      background: linear-gradient(180deg, #f2e4c8 0%, #e8d5a8 100%);
      border-right: 3px solid {DARK_BROWN};
  }}
  section[data-testid="stSidebar"],
  section[data-testid="stSidebar"] p,
  section[data-testid="stSidebar"] span,
  section[data-testid="stSidebar"] div,
  section[data-testid="stSidebar"] li,
  section[data-testid="stSidebar"] small,
  section[data-testid="stSidebar"] strong {{ color: #7A3B3B !important; font-weight: 600 !important; }}
  section[data-testid="stSidebar"] h2 {{
      font-family: 'Playfair Display', serif !important;
      color: #7A3B3B !important; font-size: 1.35rem !important; font-weight: 700 !important;
      border-bottom: 2px solid {SAGE_GREEN}; padding-bottom: 6px; margin-bottom: 10px;
  }}
  section[data-testid="stSidebar"] h3 {{
      font-family: 'Playfair Display', serif !important;
      color: #7A3B3B !important; font-size: 1.0rem !important; font-weight: 700 !important;
      background: linear-gradient(90deg, {SAGE_GREEN}33, transparent);
      border-left: 4px solid {SAGE_GREEN}; padding: 5px 10px;
      border-radius: 0 5px 5px 0; margin: 12px 0 6px 0;
  }}
  section[data-testid="stSidebar"] label,
  section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{
      color: #7A3B3B !important; font-weight: 700 !important; font-size: 0.9rem !important;
  }}
  section[data-testid="stSidebar"] [data-baseweb="select"] span,
  section[data-testid="stSidebar"] [data-baseweb="select"] div,
  section[data-testid="stSidebar"] [data-baseweb="tag"] span {{
      color: #7A3B3B !important; font-weight: 600 !important;
  }}
  section[data-testid="stSidebar"] [data-baseweb="select"] [data-testid="stMarkdownContainer"] p,
  section[data-testid="stSidebar"] input::placeholder {{
      color: #D4744A !important; font-weight: 600 !important;
  }}
  section[data-testid="stSidebar"] [aria-placeholder],
  section[data-testid="stSidebar"] [placeholder] {{
      color: #D4744A !important;
  }}
  section[data-testid="stSidebar"] [data-baseweb="select"] > div > div[aria-expanded] span[aria-live],
  section[data-testid="stSidebar"] [data-baseweb="select"] .css-1wa3eu0-placeholder,
  section[data-testid="stSidebar"] [class*="placeholder"] {{
      color: #D4744A !important; font-weight: 600 !important;
  }}
  section[data-testid="stSidebar"] input {{
      background: #fffaf2 !important; border: 1.5px solid {BORDER_COLOR} !important;
      color: #7A3B3B !important; font-weight: 600 !important; border-radius: 6px !important;
  }}
  section[data-testid="stSidebar"] .stButton > button {{
      background: {DARK_BROWN} !important; color: {CREAM} !important;
      font-weight: 700 !important; border-radius: 8px !important;
      border: none !important; padding: 10px !important; font-size: 0.9rem !important;
  }}
  section[data-testid="stSidebar"] .stButton > button p,
  section[data-testid="stSidebar"] .stButton > button span,
  section[data-testid="stSidebar"] .stButton > button div {{
      color: {CREAM} !important; font-weight: 700 !important;
  }}
  section[data-testid="stSidebar"] .stButton > button:hover {{ background: {SAGE_GREEN} !important; }}
  section[data-testid="stSidebar"] .stButton > button:hover p,
  section[data-testid="stSidebar"] .stButton > button:hover span,
  section[data-testid="stSidebar"] .stButton > button:hover div {{
      color: {CREAM} !important;
  }}

  /* Download button below each chart */
  .stDownloadButton > button {{
      background: {SAGE_GREEN}; color: white; border: none;
      border-radius: 6px; font-size: 0.78rem; padding: 4px 12px; margin-top: 4px;
  }}
  .stDownloadButton > button:hover {{ background: {DARK_BROWN}; }}
  hr {{ border-color: {BORDER_COLOR} !important; }}
  [data-testid="stDataFrame"] {{ border: 1px solid {BORDER_COLOR}; border-radius: 8px; }}
</style>
""", unsafe_allow_html=True)

# =============================================================================
# PAGE HEADER BANNER
# Rendered as raw HTML for full design control (gradient, fonts, shadow).
# =============================================================================
st.markdown("""
<div class="dashboard-header">
  <h1>🎬 Movie Analytics Dashboard</h1>
  <p>
    Explore the <strong>TMDB 5000 Movies</strong> dataset interactively.
    Analyze ratings, revenue, genres, budgets, popularity, and release trends from <strong>1916 to 2017</strong>.
    Use the sidebar to filter by date range, genre, language, budget, revenue, popularity, runtime, and rating.
    Every chart is downloadable.
  </p>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# DATA LOADER
#
# @st.cache_data  →  Streamlit caches the result after the first run.
#                    The CSV is only read once; subsequent reruns use memory.
#
# CLEANING STEPS PERFORMED:
#   1. release_date  : string → datetime (invalid dates become NaT)
#   2. release_year  : extracted as integer from release_date
#   3. Numeric cols  : coerce to float/int (non-numeric become NaN)
#   4. genres        : JSON string → Python list of genre name strings
#   5. keywords      : JSON string → Python list of keyword name strings
#   6. dropna        : rows missing any key analysis column are removed
#
# ROWS AFTER CLEANING: ~4,800 (original file has ~4,803 rows)
# =============================================================================
@st.cache_data
def load_data():
    # Read the raw CSV — all columns are initially strings or numbers
    df = pd.read_csv("tmdb_5000_movies.csv")

    # Convert release_date string to a proper pandas Timestamp
    # errors='coerce' turns unparseable values into NaT instead of crashing
    df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')

    # Create a standalone year column for groupby operations in charts
    df['release_year'] = df['release_date'].dt.year

    # Ensure numeric columns are actually numeric (some rows may have stray text)
    for col in ['revenue', 'budget', 'runtime', 'popularity', 'vote_count']:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Parse genres column: '[{"id": 18, "name": "Drama"}, ...]' → ['Drama', ...]
    # ast.literal_eval is safer than eval() — it only parses Python literals
    df['genres'] = df['genres'].apply(
        lambda x: [i['name'] for i in ast.literal_eval(x)] if pd.notna(x) else [])

    # Parse keywords column similarly (only if the column exists in the CSV)
    df['keywords_list'] = df['keywords'].apply(
        lambda x: [i['name'] for i in ast.literal_eval(x)] if pd.notna(x) else []
    ) if 'keywords' in df.columns else [[] for _ in range(len(df))]

    # Drop rows where any critical analysis column is missing
    # This ensures no NaN values cause chart errors downstream
    df = df.dropna(subset=['vote_average', 'revenue', 'release_year',
                           'budget', 'popularity', 'runtime', 'release_date'])
    return df

# Load the dataset (cached after first run)
df = load_data()

# =============================================================================
# SIDEBAR FILTERS
# Delegates ALL sidebar widget creation and filter logic to filters.py
# Returns:
#   df2          → filtered copy of df based on user-selected sidebar values
#   filter_state → dict of active filter values (used for the badge below)
# =============================================================================
df2, filter_state = render_filters(df)

# =============================================================================
# ACTIVE FILTER BADGE
# Shows a highlighted banner listing which filters are currently active
# and how many movies remain after filtering.
# If no filters are active, shows a green success banner with total count.
# =============================================================================
active = []   # List of human-readable filter descriptions

# Build the active filter summary strings
if filter_state["selected_movie"]:
    active.append(f"🔎 {', '.join(filter_state['selected_movie'])}")
if filter_state["selected_languages"]:
    active.append(f"🌐 {', '.join(filter_state['selected_languages'])}")
if filter_state["selected_genres"]:
    active.append(f"🎭 {', '.join(filter_state['selected_genres'])}")
if filter_state["min_rating"] > 0 or filter_state["max_rating"] < 10:
    active.append(f"⭐ {filter_state['min_rating']}–{filter_state['max_rating']}")
if filter_state["budget_min"] > 0 or filter_state["budget_max"] < round(filter_state["budget_max_raw"]/1e6, 1):
    active.append(f"💰 ${filter_state['budget_min']}M–${filter_state['budget_max']}M")

if active:
    # Blue info box: shows pipe-separated active filters + remaining movie count
    st.info("**Active Filters:** " + " | ".join(active) + f"  →  **{len(df2):,} movies**")
else:
    # Green box: no filters applied, showing full dataset
    st.success(f"No filters active — showing all **{len(df2):,} movies**")

# =============================================================================
# SEARCH RESULTS PANEL
# Only shown when the user has searched for specific movie titles.
# Displays a formatted table of matching movies with formatted revenue/budget.
# =============================================================================
if filter_state["selected_movie"]:
    label = ', '.join(filter_state["selected_movie"])
    st.subheader(f'🔎 Search Results: "{label}"')
    if df2.empty:
        st.warning(f'No movies found matching "{label}".')
    else:
        st.success(f'Found **{len(df2)}** movie(s)')
        # Select the most useful columns for the results table
        dcols = ['title','vote_average','release_year','revenue','budget',
                 'popularity','runtime','original_language']
        dcols = [c for c in dcols if c in df2.columns]  # Safety: skip missing cols
        sd = df2[dcols].copy()
        # Make column headers human-friendly (underscores → spaces, title case)
        sd.columns = [c.replace('_',' ').title() for c in sd.columns]
        # Format revenue and budget as "123.4M" strings for readability
        sd['Revenue'] = (df2['revenue']/1e6).round(1).astype(str) + 'M'
        sd['Budget']  = (df2['budget']/1e6).round(1).astype(str)  + 'M'
        st.dataframe(sd.reset_index(drop=True), use_container_width=True)
    st.divider()

# =============================================================================
# KPI METRIC CARDS
# Six summary statistics displayed in a horizontal row of cards.
# All values are computed on df2 (the filtered dataset) so they update
# whenever the user applies new sidebar filters.
#
# Metrics shown:
#   Total Movies   → row count of filtered df
#   Avg Rating     → mean of vote_average (0–10)
#   Total Revenue  → sum of revenue in billions USD
#   Avg Runtime    → mean runtime in minutes
#   Avg Budget     → mean budget in millions USD
#   Avg Popularity → mean TMDB popularity score
# =============================================================================
st.markdown("### 📊 Key Metrics")
k1,k2,k3,k4,k5,k6 = st.columns(6)   # 6 equal-width columns across the page
k1.metric("Total Movies",   f"{len(df2):,}")
k2.metric("Avg Rating",     f"{df2['vote_average'].mean():.2f}" if len(df2) else "N/A")
k3.metric("Total Revenue",  f"${df2['revenue'].sum()/1e9:.2f}B" if len(df2) else "N/A")
k4.metric("Avg Runtime",    f"{df2['runtime'].mean():.0f} min"  if len(df2) else "N/A")
k5.metric("Avg Budget",     f"${df2['budget'].mean()/1e6:.1f}M" if len(df2) else "N/A")
k6.metric("Avg Popularity", f"{df2['popularity'].mean():.1f}"   if len(df2) else "N/A")
st.divider()

# Guard: if no movies match the filters, stop execution here
# (avoids passing empty DataFrames to chart functions which would crash)
if df2.empty:
    st.warning("⚠️ No movies match the current filters. Please adjust the sidebar filters.")
    st.stop()

# =============================================================================
# ALL 12 CHARTS
# Delegates to charts.py → render_all_charts(df2)
# Charts are arranged in a 6-row × 2-column grid:
#   Row 1: Top 10 Genres          | Rating Distribution
#   Row 2: Revenue vs Rating      | Runtime by Rating Category
#   Row 3: Movies per Year        | Budget vs Revenue
#   Row 4: Popularity vs Rating   | Vote Count Distribution
#   Row 5: Top 10 Languages       | Revenue by Year
#   Row 6: Avg Rating by Genre    | Budget Distribution
# =============================================================================
render_all_charts(df2)

# =============================================================================
# DATA TABLES
# Two sortable tables displayed below all charts:
#   1. Top 10 highest-rated movies in the current filtered set
#   2. The complete filtered dataset (paginated, height-capped)
# Revenue and budget are formatted as "X.XM" strings for readability.
# =============================================================================
st.divider()
st.markdown("### 🏆 Top 10 Highest Rated Movies (Filtered)")
dcols = ['title','vote_average','revenue','budget','popularity',
         'runtime','release_year','original_language']
dcols = [c for c in dcols if c in df2.columns]
top10 = df2.nlargest(10,'vote_average')[dcols].reset_index(drop=True).copy()
top10['revenue'] = (top10['revenue']/1e6).round(1).astype(str) + 'M'
top10['budget']  = (top10['budget']/1e6).round(1).astype(str)  + 'M'
st.dataframe(top10, use_container_width=True)

st.markdown("### 📋 Full Filtered Dataset")
st.caption(f"Showing {len(df2):,} movies matching all current filters")
full_d = df2[dcols].copy().reset_index(drop=True)
full_d['revenue'] = (df2['revenue'].values/1e6).round(1).astype(str)
full_d['budget']  = (df2['budget'].values/1e6).round(1).astype(str)
st.dataframe(full_d, use_container_width=True, height=320)

# =============================================================================
# FOOTER
# Summarises dataset info, file structure, theme, and lists all 12 charts.
# =============================================================================
st.divider()
st.markdown(f"""
<div style="background:{CARD_BG};padding:28px 36px;border-radius:14px;
            border-left:5px solid {SAGE_GREEN};margin-top:10px;
            box-shadow:0 2px 10px rgba(92,61,46,0.08);">
  <h4 style="color:{DARK_BROWN};margin-top:0;font-family:'Playfair Display',serif;font-size:1.25rem;">
      📋 Dashboard Information
  </h4>
  <div style="color:{DARK_BROWN};font-size:14px;line-height:2.3;">
      <b>Dataset:</b> TMDB 5000 Movies (1916–2017)<br>
      <b>Total Records Available:</b> {len(df):,} movies<br>
      <b>Currently Displayed:</b> {len(df2):,} movies<br>
      <b>Files:</b> app.py · charts.py · filters.py<br>
      <b>Theme:</b> Light Brown &amp; Sage Green · Built with Streamlit &amp; Matplotlib
  </div>
  <div style="margin-top:16px;border-top:1px solid {BORDER_COLOR};padding-top:14px;">
      <b style="color:{DARK_BROWN};font-size:14px;">📊 Charts in this Dashboard:</b>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px 24px;margin-top:8px;font-size:13px;color:{DARK_BROWN};">
          <span>🎭 Top 10 Genres</span>
          <span>⭐ Rating Distribution</span>
          <span>💰 Revenue vs Rating</span>
          <span>⏱️ Runtime by Rating Category</span>
          <span>📅 Movies per Year</span>
          <span>💵 Budget vs Revenue</span>
          <span>🔥 Popularity vs Rating</span>
          <span>🗳️ Vote Count Distribution</span>
          <span>🌐 Top 10 Original Languages</span>
          <span>📈 Revenue by Year</span>
          <span>🏆 Average Rating by Genre</span>
          <span>💸 Budget Distribution</span>
      </div>
  </div>
</div>
""", unsafe_allow_html=True)
