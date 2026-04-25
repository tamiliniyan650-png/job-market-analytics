import streamlit as st
import pandas as pd

st.set_page_config(page_title="Job Market Analytics", page_icon="📊", layout="wide")

from preprocessing import preprocess
from filters import apply_all_filters, get_unique_values
import kpi as KPI
import visualisation as VIZ

st.markdown("""<style>
.stApp{background:#0F172A;color:#F1F5F9}
[data-testid="stSidebar"]{background:#1E293B}
.kpi-card{background:#1E293B;border:1px solid #334155;border-radius:12px;padding:18px;text-align:center;margin-bottom:12px}
.kpi-value{font-size:2rem;font-weight:800;color:#38BDF8}
.kpi-label{font-size:.78rem;color:#94A3B8;text-transform:uppercase}
.sec{font-size:1.1rem;font-weight:700;border-bottom:2px solid #38BDF8;margin-bottom:16px;padding-bottom:4px}
#MainMenu,footer{visibility:hidden}
</style>""", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading data...")
def load():
    return preprocess("job_market_data.csv")

df_raw = load()

# ── SIDEBAR ──
with st.sidebar:
    st.markdown("## 🔍 Filters")
    sel_ind = st.multiselect("Industry", get_unique_values(df_raw, "industry"))
    sel_loc = st.multiselect("Location", get_unique_values(df_raw, "location"))
    sel_exp = st.multiselect("Experience", get_unique_values(df_raw, "experience_level"))
    s_min, s_max = int(df_raw["avg_salary"].min()), int(df_raw["avg_salary"].max())
    sal = st.slider("Salary Range", s_min, s_max, (s_min, s_max), step=1000)
    skill_kw = st.text_input("Skill Contains")
    title_kw = st.text_input("Job Title Contains")

df = apply_all_filters(
    df_raw,
    industries=sel_ind or None,
    locations=sel_loc or None,
    experience_levels=sel_exp or None,
    min_salary=sal[0],
    max_salary=sal[1],
    skills=[skill_kw] if skill_kw else None,
    job_title_keyword=title_kw or None,
)

# ── HEADER ──
st.markdown("<div style='text-align:center;padding:20px 0 8px'><span style='font-size:2.4rem;font-weight:900;color:#38BDF8'>📊 Job Market Analytics</span></div>", unsafe_allow_html=True)
st.markdown("---")

# ── KPI CARDS ──
kpis = KPI.summary_kpis(df)

def card(icon, label, val):
    return f'<div class="kpi-card"><div style="font-size:1.4rem">{icon}</div><div class="kpi-value">{val}</div><div class="kpi-label">{label}</div></div>'

row1 = [("📋","Total Jobs",kpis["total_jobs"]),("🏢","Companies",kpis["total_companies"]),
        ("🛠","Skills",kpis["total_skills"]),("📍","Locations",kpis["total_locations"]),
        ("💰","Avg Salary",f"₹{int(kpis['avg_salary']):,}")]
row2 = [("🏆","Top Skill",kpis["top_skill"]),("📌","Top Location",kpis["top_location"]),
        ("🏭","Top Industry",kpis["top_industry"]),("🏅","Top Company",kpis["top_hiring_company"]),
        ("👥","Avg Applicants",int(kpis["avg_applicants"]))]

cols = st.columns(5)
for col, (i, l, v) in zip(cols, row1):
    col.markdown(card(i, l, v), unsafe_allow_html=True)

cols2 = st.columns(5)
for col, (i, l, v) in zip(cols2, row2):
    col.markdown(card(i, l, v), unsafe_allow_html=True)

st.markdown(f"<p style='color:#64748B;font-size:.8rem'>Showing <b style='color:#38BDF8'>{len(df)}</b> of <b>{len(df_raw)}</b> postings</p>", unsafe_allow_html=True)
st.markdown("---")

# ── TABS ──
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["🛠 Skills","💰 Salary","🌍 Location","🏭 Industry","📈 Trends","📋 Raw Data"])

# TAB 1: SKILLS
with tab1:
    st.markdown('<div class="sec">Skill Demand</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([3, 2])
    with c1:
        n_sk = st.slider("Top N Skills", 5, 30, 15, key="sk")
        st.pyplot(VIZ.plot_top_skills(df, n_sk))
    with c2:
        st.markdown("**Demand Index**")
        st.dataframe(KPI.demand_index(df).head(20), use_container_width=True, height=420)
    st.markdown("---")
    n_hm = st.slider("Heatmap Skills", 5, 20, 12, key="hm")
    st.pyplot(VIZ.plot_skill_industry_heatmap(df, n_hm))
    st.markdown("---")
    st.markdown("**Skills by Industry (Top 5)**")
    st.dataframe(KPI.skills_by_industry(df), use_container_width=True, height=300)
    st.markdown("---")
    st.markdown("**Skill → Salary Correlation**")
    st.dataframe(KPI.skill_salary_correlation(df), use_container_width=True, height=300)

# TAB 2: SALARY
with tab2:
    st.markdown('<div class="sec">Salary Insights</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.pyplot(VIZ.plot_salary_boxplot(df))
    with c2:
        st.pyplot(VIZ.plot_salary_by_industry(df))
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Salary by Experience**")
        st.dataframe(KPI.salary_by_experience(df), use_container_width=True)
    with c2:
        n_ro = st.slider("Top Roles", 5, 20, 12, key="ro")
        st.pyplot(VIZ.plot_top_roles_salary(df, n_ro))
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Company Salary Leaderboard**")
        st.dataframe(KPI.company_avg_salary(df), use_container_width=True, height=320)
    with c2:
        st.markdown("**Overall Stats**")
        for k, v in KPI.overall_salary_stats(df).items():
            st.metric(k.title(), f"₹{int(v):,}")

# TAB 3: LOCATION
with tab3:
    st.markdown('<div class="sec">Location Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        n_lo = st.slider("Top Locations", 5, 20, 12, key="lo")
        st.pyplot(VIZ.plot_jobs_by_location(df, n_lo))
    with c2:
        st.markdown("**Avg Salary by Location**")
        st.dataframe(KPI.avg_salary_by_location(df), use_container_width=True, height=380)

# TAB 4: INDUSTRY
with tab4:
    st.markdown('<div class="sec">Industry Breakdown</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.pyplot(VIZ.plot_industry_distribution(df))
    with c2:
        st.pyplot(VIZ.plot_experience_donut(df))
    st.markdown("---")
    n_co = st.slider("Top Companies", 5, 20, 12, key="co")
    st.pyplot(VIZ.plot_top_companies(df, n_co))
    st.markdown("---")
    st.markdown("**Experience Distribution by Industry**")
    exp_dist = KPI.experience_distribution(df)
    pivot = exp_dist.pivot_table(index="industry", columns="experience_level", values="count", fill_value=0)
    st.dataframe(pivot, use_container_width=True)

# TAB 5: TRENDS
with tab5:
    st.markdown('<div class="sec">Monthly Hiring Trend</div>', unsafe_allow_html=True)
    st.pyplot(VIZ.plot_hiring_trend(df))
    st.markdown("---")
    st.markdown("**Trend Data Table**")
    trend = KPI.monthly_hiring_trend(df)
    if not trend.empty:
        st.dataframe(trend, use_container_width=True)
    else:
        st.info("No date information available.")

# TAB 6: RAW DATA
with tab6:
    st.markdown('<div class="sec">Job Postings Table</div>', unsafe_allow_html=True)
    kw = st.text_input("Search table...", key="rs")
    d = df.copy()
    if kw:
        mask = d.apply(lambda c: c.astype(str).str.lower().str.contains(kw.lower()), axis=0).any(axis=1)
        d = d[mask]
    st.dataframe(d, use_container_width=True, height=500)
    st.download_button("⬇️ Download CSV", d.to_csv(index=False).encode(), "filtered_jobs.csv", "text/csv")
    st.caption(f"{len(d):,} rows × {len(d.columns)} columns")

st.markdown("---")
st.markdown("<p style='text-align:center;color:#475569;font-size:.8rem'>Job Market Analytics • Python · Pandas · Seaborn · Streamlit</p>", unsafe_allow_html=True)