import pandas as pd, numpy as np, re, os

def load_data(fp="job_market_data.csv"):
    return pd.read_csv(fp)

def explode_skills(df):
    e = df.copy(); e["skill"] = df["required_skills"].str.split(";")
    e = e.explode("skill"); e["skill"] = e["skill"].str.strip()
    return e[e["skill"] != ""]

def preprocess(fp="job_market_data.csv"):
    df = load_data(fp).drop_duplicates()
    df = df.dropna(subset=["job_title","company_name","required_skills","location"])
    for c in ["min_salary","max_salary","applicants"]: df[c] = df[c].fillna(df[c].median())
    for c in ["experience_level","industry"]: df[c] = df[c].fillna("Unknown")
    for c in ["job_title","company_name","location","industry","experience_level"]:
        df[c] = df[c].astype(str).str.strip().str.title()
    def map_exp(v):
        if re.search(r"(?i)\b(junior|entry|fresher|intern)\b", str(v)): return "Entry"
        if re.search(r"(?i)\b(mid|intermediate)\b", str(v)): return "Mid"
        if re.search(r"(?i)\b(senior|lead|principal)\b", str(v)): return "Senior"
        return str(v).strip().title()
    df["experience_level"] = df["experience_level"].apply(map_exp)
    df["avg_salary"] = (df["min_salary"] + df["max_salary"]) / 2
    df["required_skills"] = df["required_skills"].apply(
        lambda x: ";".join(s.strip().title() for s in str(x).split(";") if s.strip()) if pd.notna(x) else "")
    df["skill_count"] = df["required_skills"].apply(lambda x: len(x.split(";")) if x else 0)
    if "posted_date" in df.columns:
        df["posted_date"] = pd.to_datetime(df["posted_date"], errors="coerce")
    m, s = df["avg_salary"].mean(), df["avg_salary"].std()
    df = df[(df["avg_salary"] >= m - 3*s) & (df["avg_salary"] <= m + 3*s)]
    return df.reset_index(drop=True)