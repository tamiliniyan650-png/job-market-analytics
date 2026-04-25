import pandas as pd
from preprocessing import explode_skills

def top_skills(df, n=20): return explode_skills(df)["skill"].value_counts().head(n).rename("count")

def skills_by_industry(df):
    e = explode_skills(df)
    g = e.groupby(["industry","skill"]).size().reset_index(name="count")
    return g.sort_values(["industry","count"],ascending=[True,False]).groupby("industry").head(5).reset_index(drop=True)

def avg_skills_per_job(df): return round(df["skill_count"].mean(), 2)

def skill_salary_correlation(df, n=15):
    e = explode_skills(df)
    r = e.groupby("skill").agg(avg_salary=("avg_salary","mean"), job_count=("job_title","count"))
    return r.sort_values("job_count",ascending=False).head(n).reset_index()

def top_hiring_companies(df, n=15): return df["company_name"].value_counts().head(n).rename("job_count")

def company_avg_salary(df, n=15):
    r = df.groupby("company_name")["avg_salary"].mean().sort_values(ascending=False).head(n).reset_index()
    r.columns = ["company_name","avg_salary"]; return r

def salary_by_experience(df):
    r = df.groupby("experience_level")["avg_salary"].agg(["mean","median","min","max","count"]).round(0).reset_index()
    r.columns = ["experience_level","mean_salary","median_salary","min_salary","max_salary","job_count"]; return r

def salary_by_industry(df):
    r = df.groupby("industry")["avg_salary"].mean().sort_values(ascending=False).reset_index()
    r.columns = ["industry","avg_salary"]; return r

def salary_by_role(df, n=15):
    r = df.groupby("job_title")["avg_salary"].mean().sort_values(ascending=False).head(n).reset_index()
    r.columns = ["job_title","avg_salary"]; return r

def overall_salary_stats(df):
    s = df["avg_salary"]
    return {k: round(v,0) for k,v in [("mean",s.mean()),("median",s.median()),("min",s.min()),("max",s.max()),("std",s.std())]}

def jobs_by_location(df, n=15): return df["location"].value_counts().head(n).rename("job_count")

def avg_salary_by_location(df, n=15):
    r = df.groupby("location")["avg_salary"].mean().sort_values(ascending=False).head(n).reset_index()
    r.columns = ["location","avg_salary"]; return r

def jobs_by_industry(df): return df["industry"].value_counts().rename("job_count")

def experience_distribution(df): return df.groupby(["industry","experience_level"]).size().reset_index(name="count")

def monthly_hiring_trend(df):
    if "posted_date" not in df.columns: return pd.DataFrame()
    df = df.copy(); df["year_month"] = df["posted_date"].dt.to_period("M").astype(str)
    return df.groupby("year_month").size().reset_index(name="job_count").sort_values("year_month")

def demand_index(df):
    total = len(df); e = explode_skills(df)
    c = e["skill"].value_counts().reset_index(); c.columns = ["skill","job_count"]
    c["demand_index"] = (c["job_count"]/total*100).round(2); return c

def summary_kpis(df):
    e = explode_skills(df)
    return {"total_jobs":len(df),"total_companies":df["company_name"].nunique(),
            "total_skills":e["skill"].nunique(),"total_locations":df["location"].nunique(),
            "avg_salary":round(df["avg_salary"].mean(),0),
            "top_skill":e["skill"].value_counts().idxmax() if len(e) else "N/A",
            "top_location":df["location"].value_counts().idxmax() if len(df) else "N/A",
            "top_industry":df["industry"].value_counts().idxmax() if len(df) else "N/A",
            "top_hiring_company":df["company_name"].value_counts().idxmax() if len(df) else "N/A",
            "avg_applicants":round(df["applicants"].mean(),0)}