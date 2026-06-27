import streamlit as st
import pandas as pd
import numpy as np

# Set Streamlit page configurations
st.set_page_config(
    page_title="NEET 2025 Telangana BCA Category Dashboard",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling (Dark/Light responsive theme, modern fonts, glassmorphism cards)
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">

<style>
    /* Font overrides */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    h1, h2, h3, .metric-title {
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
    }

    /* Custom main title styling */
    .title-container {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(42, 82, 152, 0.15);
        position: relative;
        overflow: hidden;
    }
    .title-container::after {
        content: '';
        position: absolute;
        top: -50%;
        right: -30%;
        width: 300px;
        height: 300px;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 50%;
    }
    .title-container h1 {
        margin: 0;
        font-size: 2.5rem;
        letter-spacing: -0.5px;
    }
    .title-container p {
        margin: 0.5rem 0 0 0;
        opacity: 0.85;
        font-size: 1.1rem;
    }

    /* Premium card container styling */
    .kpi-card {
        background-color: var(--background-color);
        border: 1px solid rgba(128, 128, 128, 0.2);
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        margin-bottom: 1rem;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 25px rgba(42, 82, 152, 0.12);
        border-color: #2a5298;
    }
    .kpi-title {
        font-size: 0.9rem;
        color: #64748b;
        text-transform: uppercase;
        font-weight: 600;
        margin-bottom: 0.5rem;
        letter-spacing: 0.5px;
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 800;
        color: #2a5298;
        line-height: 1.2;
    }
    .kpi-subtitle {
        font-size: 0.8rem;
        color: #94a3b8;
        margin-top: 0.25rem;
    }
    
    /* Specific styles for sidebar and tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        font-weight: 600;
        font-size: 1.05rem;
        background-color: transparent;
        border-bottom: 2px solid transparent;
        transition: color 0.3s ease, border-color 0.3s ease;
        padding: 0 10px;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #2a5298;
    }
    .stTabs [aria-selected="true"] {
        color: #2a5298 !important;
        border-color: #2a5298 !important;
    }

    /* Badges */
    .probability-badge {
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.85rem;
        text-transform: uppercase;
        display: inline-block;
        text-align: center;
    }
    .high-prob { background-color: #d1fae5; color: #065f46; border: 1px solid #10b981; }
    .good-prob { background-color: #dbeafe; color: #1e40af; border: 1px solid #3b82f6; }
    .mod-prob { background-color: #fef3c7; color: #92400e; border: 1px solid #f59e0b; }
    .low-prob { background-color: #fee2e2; color: #991b1b; border: 1px solid #ef4444; }

    /* Prediction container styling */
    .predictor-card {
        border-left: 5px solid #2a5298;
        background-color: rgba(42, 82, 152, 0.03);
        padding: 1.5rem;
        border-radius: 0 12px 12px 0;
        margin-bottom: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to load data safely
@st.cache_data
def load_data():
    merit_df = pd.read_csv("bca_merit_list.csv")
    allot_df = pd.read_csv("bca_allotments.csv")
    
    # Clean score datatypes
    merit_df["Score"] = pd.to_numeric(merit_df["Score"]).fillna(0).astype(int)
    merit_df["Final Score"] = pd.to_numeric(merit_df["Final Score"]).fillna(0).astype(int)
    merit_df["State Merit Rank"] = pd.to_numeric(merit_df["State Merit Rank"]).fillna(0).astype(int)
    
    allot_df["NEET Rank"] = pd.to_numeric(allot_df["NEET Rank"]).fillna(0).astype(int)
    allot_df["State Merit Rank"] = pd.to_numeric(allot_df["State Merit Rank"]).fillna(0).astype(int)
    # Ensure Score and Final Score are filled and integers (merged from merit list)
    allot_df["Score"] = pd.to_numeric(allot_df["Score"]).fillna(0).astype(int)
    allot_df["Final Score"] = pd.to_numeric(allot_df["Final Score"]).fillna(0).astype(int)
    
    return merit_df, allot_df

try:
    merit_df, allot_df = load_data()
except Exception as e:
    st.error("Error loading data. Please make sure that you run 'extract_data.py' first to extract CSV files.")
    st.info("Run `python extract_data.py` in your terminal.")
    st.stop()

# Title Container
st.markdown("""
<div class="title-container">
    <h1>NEET 2025 Telangana Admission Dashboard</h1>
    <p>Targeted Insights & Predictor Tool exclusively for <b>BC-A (Backward Class - A)</b> Candidates</p>
</div>
""", unsafe_allow_html=True)

# Sidebar Filters
st.sidebar.markdown("### 🩺 NEET 2025 BC-A Portal")
st.sidebar.markdown("Use filters below to query candidates in the Final Merit List and College Allotments.")

gender_sidebar = st.sidebar.radio("Gender Category Focus", ["BCA Female & Male", "BCA Female Only", "BCA Male Only"])

# Map gender selection
if gender_sidebar == "BCA Female Only":
    gender_filter_val = "F"
elif gender_sidebar == "BCA Male Only":
    gender_filter_val = "M"
else:
    gender_filter_val = "ALL"

# Top Metric Cards Row
m_col1, m_col2, m_col3, m_col4 = st.columns(4)

with m_col1:
    bca_merit_count = len(merit_df[merit_df["Gender"] == gender_filter_val]) if gender_filter_val != "ALL" else len(merit_df)
    gender_title = "Female " if gender_filter_val == "F" else "Male " if gender_filter_val == "M" else ""
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">{gender_title}BCA in Merit List</div>
        <div class="kpi-value">{bca_merit_count}</div>
        <div class="kpi-subtitle">Eligible for web options</div>
    </div>
    """, unsafe_allow_html=True)

with m_col2:
    bca_allot_count = len(allot_df[allot_df["Gender"] == gender_filter_val]) if gender_filter_val != "ALL" else len(allot_df)
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">BCA Seats Allotted</div>
        <div class="kpi-value">{bca_allot_count}</div>
        <div class="kpi-subtitle">Convenor Quota (Phase 2 / Latest)</div>
    </div>
    """, unsafe_allow_html=True)

with m_col3:
    # Filter allotments with valid scores (Score > 0)
    score_df = allot_df if gender_filter_val == "ALL" else allot_df[allot_df["Gender"] == gender_filter_val]
    valid_scores = score_df[score_df["Score"] > 0]["Score"]
    
    if not valid_scores.empty:
        score_range = f"{valid_scores.min()} - {valid_scores.max()}"
        avg_score = int(valid_scores.mean())
    else:
        score_range = "N/A"
        avg_score = 0
        
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">BCA Allotment Marks Range</div>
        <div class="kpi-value">{score_range}</div>
        <div class="kpi-subtitle">Average Allotment Score: {avg_score}</div>
    </div>
    """, unsafe_allow_html=True)

with m_col4:
    rank_df = allot_df if gender_filter_val == "ALL" else allot_df[allot_df["Gender"] == gender_filter_val]
    valid_ranks = rank_df[rank_df["NEET Rank"] > 0]["NEET Rank"]
    
    if not valid_ranks.empty:
        rank_range = f"{valid_ranks.min()} - {valid_ranks.max()}"
        min_rank = valid_ranks.min()
    else:
        rank_range = "N/A"
        min_rank = 0
        
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">BCA NEET Rank Range</div>
        <div class="kpi-value">{rank_range}</div>
        <div class="kpi-subtitle">Cutoff Rank (Highest): {valid_ranks.max() if not valid_ranks.empty else 'N/A'}</div>
    </div>
    """, unsafe_allow_html=True)

# Main Content Tabs
tab1, tab2, tab3 = st.tabs([
    "📂 Merit List Candidates", 
    "🏥 College-wise Allotment Statistics", 
    "🔮 NEET BCA Seat Predictor"
])

# =====================================================================
# TAB 1: MERIT LIST EXPLORER
# =====================================================================
with tab1:
    st.header("Final Merit List 2025 - BC-A Candidates")
    st.write("Browse and filter all BC-A candidates from the official Telangana Final Merit List.")
    
    # Filter the merit list
    filtered_merit = merit_df.copy()
    if gender_filter_val != "ALL":
        filtered_merit = filtered_merit[filtered_merit["Gender"] == gender_filter_val]
        
    # Additional filters inside Tab 1
    t1_c1, t1_c2, t1_c3 = st.columns(3)
    
    with t1_c1:
        search_name = st.text_input("Search Candidate Name / Roll No", "", key="search_merit_input")
        if search_name:
            filtered_merit = filtered_merit[
                filtered_merit["Name"].str.contains(search_name, case=False, na=False) |
                filtered_merit["Roll Number"].astype(str).str.contains(search_name, na=False)
            ]
            
    with t1_c2:
        ews_filter = st.selectbox("EWS Status", ["All", "EWS Only", "Non-EWS Only"])
        if ews_filter == "EWS Only":
            filtered_merit = filtered_merit[filtered_merit["EWS"] == "YES"]
        elif ews_filter == "Non-EWS Only":
            filtered_merit = filtered_merit[filtered_merit["EWS"] == "NO"]
            
    with t1_c3:
        minority_filter = st.selectbox("Minority Category", ["All", "Minority Only (MSM, etc.)", "Non-Minority Only"])
        if minority_filter == "Minority Only (MSM, etc.)":
            filtered_merit = filtered_merit[filtered_merit["Minority"] != "NONE"]
        elif minority_filter == "Non-Minority Only":
            filtered_merit = filtered_merit[filtered_merit["Minority"] == "NONE"]

    # Marks slider
    min_m, max_m = int(merit_df["Score"].min()), int(merit_df["Score"].max())
    score_slider = st.slider("Filter by NEET Marks", min_m, max_m, (min_m, max_m), step=1, key="merit_score_slider")
    filtered_merit = filtered_merit[
        (filtered_merit["Score"] >= score_slider[0]) & 
        (filtered_merit["Score"] <= score_slider[1])
    ]

    st.markdown(f"**Showing {len(filtered_merit)} candidates** matching current filters.")
    
    # Display table
    st.dataframe(
        filtered_merit[[
            "S.No", "Roll Number", "Name", "Gender", 
            "State Merit Rank", "Score", "Final Score", 
            "EWS", "Minority"
        ]].sort_values("State Merit Rank"),
        use_container_width=True,
        hide_index=True
    )

# =====================================================================
# TAB 2: COLLEGE-WISE ALLOTMENT EXPLORER
# =====================================================================
with tab2:
    st.header("College-wise Allotment & Cutoff Stats (BCA Category)")
    st.write("Select a specific college to view candidate details or examine general cutoffs across all institutions.")
    
    # Allotment filters
    t2_c1, t2_c2 = st.columns(2)
    
    with t2_c1:
        # College dropdown
        colleges_list = sorted(allot_df["College"].unique())
        selected_college = st.selectbox("Select Medical / Dental College", ["All Colleges"] + colleges_list)
        
    with t2_c2:
        # Course filter (MBBS vs BDS)
        selected_course = st.selectbox("Select Course", ["All Courses", "MBBS", "BDS"])

    # Base filtered allotments
    filtered_allot = allot_df.copy()
    if gender_filter_val != "ALL":
        filtered_allot = filtered_allot[filtered_allot["Gender"] == gender_filter_val]
    if selected_college != "All Colleges":
        filtered_allot = filtered_allot[filtered_allot["College"] == selected_college]
    if selected_course != "All Courses":
        filtered_allot = filtered_allot[filtered_allot["Course"] == selected_course]

    # Display college summary if a specific college is selected
    if selected_college != "All Colleges":
        st.markdown(f"### 🏥 {selected_college} Summary")
        
        # Sub-stats for specific college
        sub_c1, sub_c2, sub_c3 = st.columns(3)
        with sub_c1:
            total_seats = len(filtered_allot)
            st.metric("BCA Seats Allotted", total_seats)
        with sub_c2:
            ranks = filtered_allot[filtered_allot["NEET Rank"] > 0]["NEET Rank"]
            best_rank = ranks.min() if not ranks.empty else "N/A"
            st.metric("Best Allotted NEET Rank", f"{best_rank}")
        with sub_c3:
            scores = filtered_allot[filtered_allot["Score"] > 0]["Score"]
            cutoff_score = scores.min() if not scores.empty else "N/A"
            st.metric("Cutoff Score (Minimum Marks)", f"{cutoff_score}")
            
        # Cutoff breakdown by quota
        st.markdown("#### Seat Category Cutoff Breakdown")
        quota_breakdown = []
        for quota in filtered_allot["Allotted Quota"].unique():
            quota_allots = filtered_allot[filtered_allot["Allotted Quota"] == quota]
            q_ranks = quota_allots["NEET Rank"]
            q_scores = quota_allots[quota_allots["Score"] > 0]["Score"]
            
            quota_breakdown.append({
                "Allotted Quota / Category": quota,
                "Seats Filled": len(quota_allots),
                "Opening NEET Rank (Min)": q_ranks.min(),
                "Closing NEET Rank (Max)": q_ranks.max(),
                "Opening Score (Max Marks)": q_scores.max() if not q_scores.empty else "N/A",
                "Closing Score (Cutoff Marks)": q_scores.min() if not q_scores.empty else "N/A"
            })
        st.table(pd.DataFrame(quota_breakdown))

    st.markdown("#### Candidate Allotment Details")
    st.dataframe(
        filtered_allot[[
            "College", "Course", "NEET Rank", "Roll Number", 
            "Name", "Candidate Category", "Gender", 
            "Allotted Quota", "Score", "Admission Details"
        ]].sort_values("NEET Rank"),
        use_container_width=True,
        hide_index=True
    )
    
    # Cutoff table for all colleges
    if selected_college == "All Colleges":
        st.markdown("---")
        st.markdown("### 📊 Overall College Cutoffs (BCA Quota)")
        st.write("This table shows the closing (maximum) rank and closing (minimum) score allotted under BCA Quota (`BCA-GEN` and `BCA-FEM`) for all colleges.")
        
        college_cutoffs = []
        for college in colleges_list:
            coll_allots = allot_df[(allot_df["College"] == college)]
            
            # Quota filters
            bca_gen_allots = coll_allots[coll_allots["Allotted Quota"] == "BCA-GEN"]
            bca_fem_allots = coll_allots[coll_allots["Allotted Quota"] == "BCA-FEM"]
            
            gen_rank = bca_gen_allots["NEET Rank"].max() if not bca_gen_allots.empty else np.nan
            gen_score = coll_allots[(coll_allots["Allotted Quota"] == "BCA-GEN") & (coll_allots["Score"] > 0)]["Score"].min() if not bca_gen_allots.empty else np.nan
            
            fem_rank = bca_fem_allots["NEET Rank"].max() if not bca_fem_allots.empty else np.nan
            fem_score = coll_allots[(coll_allots["Allotted Quota"] == "BCA-FEM") & (coll_allots["Score"] > 0)]["Score"].min() if not bca_fem_allots.empty else np.nan
            
            course_type = coll_allots["Course"].iloc[0] if not coll_allots.empty else "MBBS"
            
            # Only add if there was at least one allotment
            if not np.isnan(gen_rank) or not np.isnan(fem_rank):
                college_cutoffs.append({
                    "College": college,
                    "Course": course_type,
                    "BCA General Cutoff Rank": gen_rank if not np.isnan(gen_rank) else "No Seats",
                    "BCA General Cutoff Marks": int(gen_score) if not np.isnan(gen_score) else "No Seats",
                    "BCA Female Cutoff Rank": fem_rank if not np.isnan(fem_rank) else "No Seats",
                    "BCA Female Cutoff Marks": int(fem_score) if not np.isnan(fem_score) else "No Seats",
                })
                
        df_cutoffs = pd.DataFrame(college_cutoffs)
        st.dataframe(
            df_cutoffs.sort_values(
                by=["Course", "BCA General Cutoff Rank"], 
                ascending=[True, True], 
                key=lambda col: col.map(lambda x: float('inf') if x == "No Seats" else x)
            ),
            use_container_width=True,
            hide_index=True
        )

# =====================================================================
# TAB 3: BCA ADMISSION PREDICTOR
# =====================================================================
with tab3:
    st.header("🔮 NEET 2025 Telangana BCA Seat Predictor")
    st.write("Enter your NEET details to find out your probability of securing a seat under the BC-A quota based on the 2025 allotment data.")
    
    st.markdown("""
    <div class="predictor-card">
        <h3>How it works:</h3>
        <p>We compare your NEET details against the 2025 closing cutoff values of all colleges where seats were allotted to BCA candidates.
        You can choose to predict based on your **All India Rank (AIR)**, **Telangana State Merit Rank (SMR)**, or **NEET Score (Marks)**:
        <ul>
            <li><b>Ranks (AIR & SMR):</b> Lower numbers represent better ranks. A rank equal to or lower than the opening rank gives a <b>Very High</b> probability.</li>
            <li><b>Marks/Scores:</b> Higher marks represent better performance. Marks equal to or higher than the opening marks give a <b>Very High</b> probability.</li>
            <li><b>Special Reservations:</b> By default, we exclude special reservation seats (PH, CAP, NCC, Sports, etc.) from the cutoff calculation because they have extremely low cutoffs (high ranks/low marks) which would otherwise give you misleadingly optimistic predictions. Check the box below if you belong to any of these special reservation categories.</li>
        </ul>
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    p_col1, p_col2 = st.columns(2)
    
    with p_col1:
        metric_mode = st.radio(
            "Select Prediction Metric",
            ["NEET All India Rank (AIR)", "Telangana State Merit Rank (SMR)", "NEET Score (Marks)"],
            horizontal=True,
            key="predictor_metric_mode"
        )
        
        # Render appropriate input field depending on prediction mode
        if metric_mode == "NEET All India Rank (AIR)":
            input_val = st.number_input(
                "Enter your NEET All India Rank (AIR)",
                min_value=1,
                max_value=1500000,
                value=75000,
                step=1,
                key="predictor_air_input"
            )
        elif metric_mode == "Telangana State Merit Rank (SMR)":
            input_val = st.number_input(
                "Enter your Telangana State Merit Rank (SMR)",
                min_value=1,
                max_value=50000,
                value=500,
                step=1,
                key="predictor_smr_input"
            )
        else:
            input_val = st.number_input(
                "Enter your NEET Marks (Score)",
                min_value=0,
                max_value=720,
                value=500,
                step=1,
                key="predictor_marks_input"
            )
            
    with p_col2:
        cand_gender = st.selectbox("Candidate Gender", ["Female", "Male"])
        pred_course = st.selectbox("Course Preference", ["MBBS", "BDS"])
        include_special = st.checkbox(
            "I belong to a Special Reservation category (PH, CAP, NCC, PMC, Sports, etc.)",
            value=False,
            key="predictor_special_reservation"
        )
        
    # Perform prediction
    if st.button("Predict Colleges", use_container_width=True, key="predict_button"):
        st.markdown("### 📈 Admission Probability Report")
        
        # Get allotments for the selected course
        c_allots = allot_df[allot_df["Course"] == pred_course]
        
        # Determine target quotas based on gender
        # Females can opt for BCA-FEM or BCA-GEN. Males can only opt for BCA-GEN.
        if cand_gender == "Female":
            target_quotas = {"BCA-FEM", "BCA-GEN"}
        else:
            target_quotas = {"BCA-GEN"}
            
        predictions = []
        
        # Unique list of colleges for the course
        colleges_to_check = c_allots["College"].unique()
        
        for college in colleges_to_check:
            # Filter allotments for this college and target quotas
            coll_df = c_allots[(c_allots["College"] == college) & (c_allots["Allotted Quota"].isin(target_quotas))]
            
            if coll_df.empty:
                continue
                
            # Filter out special reservations if user does not belong to one
            if not include_special:
                coll_df = coll_df[~coll_df["Admission Details"].str.contains("PH|CAP|NCC|PMC|ANG|SCL|SP", case=False, na=False)]
                
            if coll_df.empty:
                continue
                
            # Extract comparison values based on prediction mode
            if metric_mode == "NEET All India Rank (AIR)":
                series = coll_df["NEET Rank"]
                min_v = series.min()
                max_v = series.max()
                
                if input_val <= min_v:
                    prob = "Very High"
                    badge_class = "high-prob"
                    prob_order = 0
                elif input_val <= (min_v + max_v) / 2:
                    prob = "Good"
                    badge_class = "good-prob"
                    prob_order = 1
                elif input_val <= max_v:
                    prob = "Moderate (Borderline)"
                    badge_class = "mod-prob"
                    prob_order = 2
                else:
                    prob = "Low"
                    badge_class = "low-prob"
                    prob_order = 3
                    
            elif metric_mode == "Telangana State Merit Rank (SMR)":
                series = coll_df[coll_df["State Merit Rank"] > 0]["State Merit Rank"]
                if series.empty:
                    continue
                min_v = series.min()
                max_v = series.max()
                
                if input_val <= min_v:
                    prob = "Very High"
                    badge_class = "high-prob"
                    prob_order = 0
                elif input_val <= (min_v + max_v) / 2:
                    prob = "Good"
                    badge_class = "good-prob"
                    prob_order = 1
                elif input_val <= max_v:
                    prob = "Moderate (Borderline)"
                    badge_class = "mod-prob"
                    prob_order = 2
                else:
                    prob = "Low"
                    badge_class = "low-prob"
                    prob_order = 3
                    
            else: # NEET Score (Marks)
                series = coll_df[coll_df["Score"] > 0]["Score"]
                if series.empty:
                    continue
                max_v = series.max() # Best score (Opening)
                min_v = series.min() # Cutoff score (Closing)
                
                if input_val >= max_v:
                    prob = "Very High"
                    badge_class = "high-prob"
                    prob_order = 0
                elif input_val >= (min_v + max_v) / 2:
                    prob = "Good"
                    badge_class = "good-prob"
                    prob_order = 1
                elif input_val >= min_v:
                    prob = "Moderate (Borderline)"
                    badge_class = "mod-prob"
                    prob_order = 2
                else:
                    prob = "Low"
                    badge_class = "low-prob"
                    prob_order = 3
            
            predictions.append({
                "College": college,
                "Opening": min_v if metric_mode != "NEET Score (Marks)" else max_v,
                "Cutoff": max_v if metric_mode != "NEET Score (Marks)" else min_v,
                "Probability Status": prob,
                "badge": badge_class,
                "order": prob_order,
                "sort_val": max_v if metric_mode != "NEET Score (Marks)" else -min_v
            })
            
        if predictions:
            df_pred = pd.DataFrame(predictions)
            
            # Sort by probability order first, then by cutoff value
            df_pred = df_pred.sort_values(by=["order", "sort_val"])
            
            # Set dynamic table header names based on metric mode
            if metric_mode == "NEET All India Rank (AIR)":
                col_header_op = "2025 Opening AIR"
                col_header_cut = "2025 Closing Cutoff AIR"
            elif metric_mode == "Telangana State Merit Rank (SMR)":
                col_header_op = "2025 Opening State Rank"
                col_header_cut = "2025 Closing Cutoff State Rank"
            else:
                col_header_op = "2025 Opening Marks"
                col_header_cut = "2025 Closing Cutoff Marks"
                
            # Render prediction list as custom HTML table to support badges
            html_rows = ""
            for _, row in df_pred.iterrows():
                badge_html = f'<span class="probability-badge {row["badge"]}">{row["Probability Status"]}</span>'
                html_rows += f"""
                <tr>
                    <td style="padding: 12px; font-weight: 500;">{row["College"]}</td>
                    <td style="padding: 12px; text-align: center;">{row["Opening"]}</td>
                    <td style="padding: 12px; text-align: center; font-weight: 600; color: #2a5298;">{row["Cutoff"]}</td>
                    <td style="padding: 12px; text-align: center;">{badge_html}</td>
                </tr>
                """
                
            st.html(f"""
<table style="width:100%; border-collapse: collapse; border-radius: 8px; overflow: hidden; margin-top: 1rem; box-shadow: 0 4px 15px rgba(0,0,0,0.05);">
    <thead>
        <tr style="background-color: #2a5298; color: white; text-align: left;">
            <th style="padding: 12px;">College Name</th>
            <th style="padding: 12px; text-align: center;">{col_header_op}</th>
            <th style="padding: 12px; text-align: center;">{col_header_cut}</th>
            <th style="padding: 12px; text-align: center;">Admission Probability</th>
        </tr>
    </thead>
    <tbody>
        {html_rows}
    </tbody>
</table>
""")
        else:
            st.warning("No matching allotment data found to base predictions on.")
