import streamlit as st    # Widget rendering and session_state management
import pandas as pd       # Timestamp conversion for date comparison

# ISO 639-1 language code → full English name mapping
# Shared with charts.py — both files define this dict to remain self-contained
LANGUAGE_NAMES = {
    'af':'Afrikaans','ar':'Arabic','bn':'Bengali','ca':'Catalan','cn':'Cantonese',
    'cs':'Czech','cy':'Welsh','da':'Danish','de':'German','el':'Greek','en':'English',
    'eo':'Esperanto','es':'Spanish','et':'Estonian','eu':'Basque','fa':'Persian',
    'fi':'Finnish','fr':'French','gl':'Galician','gu':'Gujarati','he':'Hebrew',
    'hi':'Hindi','hr':'Croatian','hu':'Hungarian','hy':'Armenian','id':'Indonesian',
    'is':'Icelandic','it':'Italian','ja':'Japanese','ka':'Georgian','kn':'Kannada',
    'ko':'Korean','lt':'Lithuanian','lv':'Latvian','mk':'Macedonian','ml':'Malayalam',
    'mn':'Mongolian','ms':'Malay','nb':'Norwegian','nl':'Dutch','pa':'Punjabi',
    'pl':'Polish','pt':'Portuguese','ro':'Romanian','ru':'Russian','sh':'Serbo-Croatian',
    'sk':'Slovak','sl':'Slovenian','sr':'Serbian','sv':'Swedish','ta':'Tamil',
    'te':'Telugu','th':'Thai','tl':'Filipino','tr':'Turkish','uk':'Ukrainian',
    'ur':'Urdu','vi':'Vietnamese','zh':'Chinese','zu':'Zulu','xx':'Unknown',
}

# =============================================================================
# MAIN FUNCTION: render_filters
#
# Called once per page render from app.py.
# Parameters:
#   df  → the full (unfiltered) DataFrame from load_data()
# Returns:
#   df2          → filtered copy of df based on the applied filter snapshot
#   filter_state → dict of active filter values for the badge in app.py
# =============================================================================
def render_filters(df):
    """Render all sidebar filters and return filtered dataframe + filter state."""

    # ── Pre-compute min/max defaults from the FULL dataset ────────────
    # These define the "no filter" state (all records included)
    min_date        = df['release_date'].min().date()   # Earliest release date
    max_date        = df['release_date'].max().date()   # Latest release date
    budget_max_raw  = float(df['budget'].max())         # Largest budget in $
    revenue_max_raw = float(df['revenue'].max())        # Largest revenue in $
    pop_min_raw     = float(df['popularity'].min())     # Smallest popularity score
    pop_max_raw     = float(df['popularity'].max())     # Largest popularity score
    rt_min_raw      = int(df['runtime'].min())          # Shortest film in minutes
    rt_max_raw      = int(df['runtime'].max())          # Longest film in minutes

    # ── Default snapshot: represents "no filters applied" state ───────
    # Budget and revenue stored as Million $ (divided by 1e6) for display
    default_applied = {
        "start_date":   min_date,
        "end_date":     max_date,
        "search_movie": [],                               # Empty = no movie search
        "lang_filter":  [],                               # Empty = all languages
        "genre_filter": [],                               # Empty = all genres
        "rating_min":   0.0,
        "rating_max":   10.0,
        "budget_min":   0.0,
        "budget_max":   round(budget_max_raw / 1e6, 1),  # Convert to $M
        "rev_min":      0.0,
        "rev_max":      round(revenue_max_raw / 1e6, 1), # Convert to $M
        "pop_min":      round(pop_min_raw, 1),
        "pop_max":      round(pop_max_raw, 1),
        "rt_min":       rt_min_raw,
        "rt_max":       rt_max_raw,
    }

    # ── Initialise applied snapshot on FIRST run only ─────────────────
    # session_state persists across reruns within one user session
    # On first load, "applied_filters" doesn't exist yet → set defaults
    if "applied_filters" not in st.session_state:
        st.session_state["applied_filters"] = default_applied.copy()

    # ── Handle RESET button ───────────────────────────────────────────
    # Reset sets a flag (_do_reset) on one rerun, then is processed here
    # on the next rerun. This two-step approach ensures widget keys are
    # reset before they're read, avoiding stale state issues.
    if st.session_state.pop("_do_reset", False):
        # Write defaults directly into each widget's session_state key
        for k, v in default_applied.items():
            st.session_state[k] = v
        # Also update the applied snapshot so charts reflect the reset
        st.session_state["applied_filters"] = default_applied.copy()
        st.rerun()   # Re-render the full app with reset values

    # ═════════════════════════════════════════════════════════════════
    # SIDEBAR WIDGETS
    # Each widget has a key= parameter. Streamlit stores its current
    # value in st.session_state[key]. These are PENDING values —
    # they only take effect on the charts when Apply is clicked.
    # ═════════════════════════════════════════════════════════════════
    st.sidebar.markdown("## 🔍 Filters")
    st.sidebar.markdown("Adjust filters then click **Apply Filters** to update charts.")

    # ── FILTER 1: DATE RANGE ──────────────────────────────────────────
    # Two date pickers bounded by the dataset's actual date range
    st.sidebar.markdown("### 📅 Date Range")
    start_date = st.sidebar.date_input("Start Date",
                                        value=st.session_state.get("start_date", min_date),
                                        min_value=min_date, max_value=max_date,
                                        key="start_date")
    end_date   = st.sidebar.date_input("End Date",
                                        value=st.session_state.get("end_date", max_date),
                                        min_value=min_date, max_value=max_date,
                                        key="end_date")

    # ── FILTER 2: MOVIE SEARCH ────────────────────────────────────────
    # Multiselect with all unique movie titles — user can type to search
    st.sidebar.markdown("### 🔎 Search Movie")
    all_titles = sorted(df['title'].dropna().unique().tolist())
    selected_movie = st.sidebar.multiselect(
        "Search & Select Movies", options=all_titles,
        default=st.session_state.get("search_movie", []),
        placeholder="Type to search movies…", key="search_movie"
    )

    # ── FILTER 3: LANGUAGE ────────────────────────────────────────────
    # Build a dict: "English (en)" → "en" for display vs filtering
    st.sidebar.markdown("### 🌐 Original Language")
    all_lang_codes = sorted(df['original_language'].dropna().unique().tolist())
    lang_opts = {LANGUAGE_NAMES.get(c, c.upper()) + f" ({c})": c for c in all_lang_codes}
    sel_lang_labels = st.sidebar.multiselect(
        "Filter by Language", sorted(lang_opts.keys()),
        default=st.session_state.get("lang_filter", []),
        key="lang_filter"
    )

    # ── FILTER 4: GENRE ───────────────────────────────────────────────
    # Genres are stored as lists in the DataFrame — we flatten all unique values
    st.sidebar.markdown("### 🎭 Genre")
    all_genres = sorted({g for sub in df['genres'] for g in sub})  # Set comprehension to deduplicate
    selected_genres = st.sidebar.multiselect(
        "Select Genres", all_genres,
        default=st.session_state.get("genre_filter", []),
        key="genre_filter"
    )

    # ── FILTERS 5-9: NUMERICAL RANGES ────────────────────────────────
    # Each range uses two number_input widgets placed side-by-side using st.sidebar.columns(2)

    # RATING (0.0 to 10.0, step 0.1)
    st.sidebar.markdown("### ⭐ Rating Range")
    rc1, rc2 = st.sidebar.columns(2)
    min_rating = rc1.number_input("Min Rating", 0.0, 10.0,
                                   value=float(st.session_state.get("rating_min", 0.0)),
                                   step=0.1, format="%.1f", key="rating_min")
    max_rating = rc2.number_input("Max Rating", 0.0, 10.0,
                                   value=float(st.session_state.get("rating_max", 10.0)),
                                   step=0.1, format="%.1f", key="rating_max")

    # BUDGET in Million $ (stored as $M; multiplied back to $ when filtering)
    st.sidebar.markdown("### 💰 Budget (Million $)")
    bc1, bc2 = st.sidebar.columns(2)
    budget_min = bc1.number_input("Min Budget", 0.0,
                                   value=float(st.session_state.get("budget_min", 0.0)),
                                   step=1.0, key="budget_min")
    budget_max = bc2.number_input("Max Budget", 0.0,
                                   value=float(st.session_state.get("budget_max", round(budget_max_raw/1e6, 1))),
                                   step=1.0, key="budget_max")

    # REVENUE in Million $
    st.sidebar.markdown("### 🎯 Revenue (Million $)")
    rv1, rv2 = st.sidebar.columns(2)
    rev_min = rv1.number_input("Min Revenue", 0.0,
                                value=float(st.session_state.get("rev_min", 0.0)),
                                step=1.0, key="rev_min")
    rev_max = rv2.number_input("Max Revenue", 0.0,
                                value=float(st.session_state.get("rev_max", round(revenue_max_raw/1e6, 1))),
                                step=1.0, key="rev_max")

    # POPULARITY (raw TMDB score — no unit conversion needed)
    st.sidebar.markdown("### 🔥 Popularity")
    pp1, pp2 = st.sidebar.columns(2)
    pop_min = pp1.number_input("Min Pop", 0.0,
                                value=float(st.session_state.get("pop_min", round(pop_min_raw, 1))),
                                step=1.0, key="pop_min")
    pop_max = pp2.number_input("Max Pop", 0.0,
                                value=float(st.session_state.get("pop_max", round(pop_max_raw, 1))),
                                step=1.0, key="pop_max")

    # RUNTIME in minutes
    st.sidebar.markdown("### ⏱️ Runtime (min)")
    rt1, rt2 = st.sidebar.columns(2)
    rt_min = rt1.number_input("Min Runtime", 0,
                               value=int(st.session_state.get("rt_min", rt_min_raw)),
                               step=1, key="rt_min")
    rt_max = rt2.number_input("Max Runtime", 0,
                               value=int(st.session_state.get("rt_max", rt_max_raw)),
                               step=1, key="rt_max")

    st.sidebar.divider()   # Horizontal rule separating filters from action buttons

    # ── APPLY & RESET BUTTONS ─────────────────────────────────────────
    # Placed side-by-side in two equal columns
    btn_col1, btn_col2 = st.sidebar.columns(2)

    with btn_col1:
        if st.button("✅ Apply Filters", use_container_width=True, key="apply_btn",
                     type="primary"):
            # Save ALL current widget values into the applied_filters snapshot
            # From this point, charts will re-render using these confirmed values
            st.session_state["applied_filters"] = {
                "start_date":   start_date,
                "end_date":     end_date,
                "search_movie": selected_movie,
                "lang_filter":  sel_lang_labels,
                "genre_filter": selected_genres,
                "rating_min":   min_rating,
                "rating_max":   max_rating,
                "budget_min":   budget_min,
                "budget_max":   budget_max,
                "rev_min":      rev_min,
                "rev_max":      rev_max,
                "pop_min":      pop_min,
                "pop_max":      pop_max,
                "rt_min":       rt_min,
                "rt_max":       rt_max,
            }
            st.rerun()   # Re-render the app with the new applied filters

    with btn_col2:
        if st.button("🔄 Reset", use_container_width=True, key="reset_btn"):
            # Don't reset inline — set a flag and let the top of next rerun handle it
            # This avoids a timing issue where widgets are reset after they're read
            st.session_state["_do_reset"] = True
            st.rerun()

    # ═════════════════════════════════════════════════════════════════
    # APPLY FILTERING LOGIC
    # Reads from the SAVED snapshot (applied_filters), NOT live widget values.
    # This means the charts only change when Apply is clicked.
    # ═════════════════════════════════════════════════════════════════
    af = st.session_state["applied_filters"]   # Shorthand alias for the saved snapshot

    # Convert saved date values to pandas Timestamps for comparison with release_date column
    start_ts = pd.Timestamp(af["start_date"])
    end_ts   = pd.Timestamp(af["end_date"])

    # Resolve saved language labels back to ISO codes
    # (labels were stored as "English (en)" → look up to get "en")
    applied_languages = [lang_opts[l] for l in af["lang_filter"] if l in lang_opts]

    # ── PRIMARY FILTER: Boolean mask on all numeric and date columns ──
    # All conditions are combined with & (AND logic — all must be true)
    # Budget and revenue filter values are stored in $M → multiply by 1e6 to match column units
    df2 = df[
        (df['release_date'] >= start_ts) & (df['release_date'] <= end_ts) &
        (df['vote_average'] >= af["rating_min"]) & (df['vote_average'] <= af["rating_max"]) &
        (df['budget']  >= af["budget_min"] * 1e6) & (df['budget']  <= af["budget_max"] * 1e6) &
        (df['revenue'] >= af["rev_min"]    * 1e6) & (df['revenue'] <= af["rev_max"]    * 1e6) &
        (df['popularity'] >= af["pop_min"]) & (df['popularity'] <= af["pop_max"]) &
        (df['runtime'] >= af["rt_min"]) & (df['runtime'] <= af["rt_max"])
    ].copy()   # .copy() prevents SettingWithCopyWarning on downstream mutations

    # ── SECONDARY FILTERS: Applied conditionally (only if non-empty) ──
    # Genre: each movie's genres list must contain at least one selected genre
    if af["genre_filter"]:
        df2 = df2[df2['genres'].apply(lambda x: any(g in x for g in af["genre_filter"]))]

    # Language: movie's original_language must be in the selected ISO code list
    if applied_languages:
        df2 = df2[df2['original_language'].isin(applied_languages)]

    # Movie search: movie title must exactly match one of the selected titles
    if af["search_movie"]:
        df2 = df2[df2['title'].isin(af["search_movie"])]

    # ── FILTER STATE DICT ─────────────────────────────────────────────
    # Returned to app.py so it can build the active-filter badge.
    # Includes raw max values so app.py can detect whether a range filter is active.
    filter_state = {
        "selected_movie":    af["search_movie"],
        "selected_languages": applied_languages,
        "selected_genres":   af["genre_filter"],
        "min_rating":        af["rating_min"],
        "max_rating":        af["rating_max"],
        "budget_min":        af["budget_min"],
        "budget_max":        af["budget_max"],
        "budget_max_raw":    budget_max_raw,    # Full unfiltered max (for badge comparison)
        "revenue_max_raw":   revenue_max_raw,   # Full unfiltered max
        "language_names":    LANGUAGE_NAMES,
    }

    return df2, filter_state
