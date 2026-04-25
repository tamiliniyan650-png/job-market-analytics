import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.ticker as mticker
import seaborn as sns
import kpi as KPI
from preprocessing import explode_skills

BG, CARD, TXT, A1, A2, A3 = "#0F172A","#1E293B","#F1F5F9","#38BDF8","#818CF8","#34D399"

def _theme(fig, axes):
    fig.patch.set_facecolor(BG)
    for ax in ([axes] if not hasattr(axes,"__iter__") else axes):
        ax.set_facecolor(CARD)
        ax.tick_params(colors=TXT, labelsize=9)
        ax.xaxis.label.set_color(TXT); ax.yaxis.label.set_color(TXT); ax.title.set_color(TXT)
        for s in ax.spines.values(): s.set_edgecolor("#334155")
        ax.grid(color="#334155", linewidth=0.5, linestyle="--", alpha=0.6)

def _hbar(df, data, title, xlabel, fmt=None):
    fig, ax = plt.subplots(figsize=(10,6))
    colors = sns.color_palette("cool", len(data))
    bars = ax.barh(data.index, data.values, color=colors, edgecolor="none", height=0.65)
    for b,v in zip(bars,data.values):
        ax.text(b.get_width()+1, b.get_y()+b.get_height()/2, fmt(v) if fmt else str(v), va="center", color=TXT, fontsize=9)
    ax.set_title(title, fontsize=13, fontweight="bold", pad=15); ax.set_xlabel(xlabel, fontsize=10); ax.invert_yaxis()
    _theme(fig, ax); fig.tight_layout(); return fig

def plot_top_skills(df, n=15):    return _hbar(df, KPI.top_skills(df,n).sort_values(), f"Top {n} Skills", "Job Postings")
def plot_jobs_by_location(df, n=12): return _hbar(df, KPI.jobs_by_location(df,n).sort_values(), f"Top {n} Locations", "Jobs")
def plot_salary_by_industry(df):
    s = KPI.salary_by_industry(df).sort_values("avg_salary")
    return _hbar(df, s.set_index("industry")["avg_salary"], "Avg Salary by Industry", "Avg Salary", lambda v: f"{v/1000:.0f}K")
def plot_top_roles_salary(df, n=12):
    s = KPI.salary_by_role(df,n).sort_values("avg_salary")
    return _hbar(df, s.set_index("job_title")["avg_salary"], f"Top {n} High-Paying Roles", "Avg Salary", lambda v: f"{v/1000:.0f}K")

def plot_top_companies(df, n=12):
    c = KPI.top_hiring_companies(df,n)
    fig, ax = plt.subplots(figsize=(11,5))
    bars = ax.bar(c.index, c.values, color=sns.color_palette("flare",len(c)), edgecolor="none", width=0.65)
    for b,v in zip(bars,c.values): ax.text(b.get_x()+b.get_width()/2, b.get_height()+.3, str(v), ha="center", color=TXT, fontsize=9)
    ax.set_title(f"Top {n} Hiring Companies", fontsize=13, fontweight="bold"); ax.set_xticklabels(c.index, rotation=40, ha="right", fontsize=8)
    _theme(fig,ax); fig.tight_layout(); return fig

def plot_salary_boxplot(df):
    order = [o for o in ["Entry","Mid","Senior"] if o in df["experience_level"].unique()]
    fig, ax = plt.subplots(figsize=(9,5))
    sns.boxplot(data=df, x="experience_level", y="avg_salary", order=order, palette={"Entry":A3,"Mid":A1,"Senior":A2}, ax=ax)
    ax.set_title("Salary by Experience Level", fontsize=13, fontweight="bold")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"{x/1000:.0f}K"))
    _theme(fig,ax); fig.tight_layout(); return fig

def plot_hiring_trend(df):
    trend = KPI.monthly_hiring_trend(df)
    fig, ax = plt.subplots(figsize=(10,4))
    if trend.empty: ax.text(0.5,0.5,"No date data",transform=ax.transAxes,ha="center",color=TXT)
    else:
        ax.plot(trend["year_month"],trend["job_count"],color=A1,linewidth=2.5,marker="o",markersize=6)
        ax.fill_between(trend["year_month"],trend["job_count"],alpha=0.15,color=A1)
        ax.set_xticks(range(len(trend))); ax.set_xticklabels(trend["year_month"],rotation=45,ha="right",fontsize=8)
    ax.set_title("Monthly Hiring Trend", fontsize=13, fontweight="bold"); _theme(fig,ax); fig.tight_layout(); return fig

def plot_industry_distribution(df):
    c = KPI.jobs_by_industry(df)
    fig, ax = plt.subplots(figsize=(8,6))
    ax.pie(c.values, labels=c.index, autopct="%1.1f%%", colors=sns.color_palette("Set2",len(c)),
           startangle=140, wedgeprops={"edgecolor":BG,"linewidth":2})
    ax.set_title("Job Distribution by Industry", fontsize=13, fontweight="bold", color=TXT)
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG); fig.tight_layout(); return fig

def plot_experience_donut(df):
    c = df["experience_level"].value_counts()
    fig, ax = plt.subplots(figsize=(7,5))
    ax.pie(c.values, labels=c.index, autopct="%1.1f%%", colors=[A3,A1,A2][:len(c)],
           startangle=90, wedgeprops={"edgecolor":BG,"linewidth":3,"width":0.55})
    ax.set_title("Jobs by Experience Level", fontsize=13, fontweight="bold", color=TXT)
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG); fig.tight_layout(); return fig

def plot_skill_industry_heatmap(df, top_skills=15):
    e = explode_skills(df); top = e["skill"].value_counts().head(top_skills).index.tolist()
    pivot = e[e["skill"].isin(top)].groupby(["industry","skill"]).size().unstack(fill_value=0)[top]
    fig, ax = plt.subplots(figsize=(14,5))
    sns.heatmap(pivot, annot=True, fmt="d", cmap="YlOrRd", linewidths=0.5, ax=ax, annot_kws={"size":9})
    ax.set_title("Skill Demand by Industry", fontsize=13, fontweight="bold")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right", fontsize=8)
    _theme(fig,ax); fig.tight_layout(); return fig