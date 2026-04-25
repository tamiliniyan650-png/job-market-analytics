import pandas as pd
from typing import List, Optional

def filter_by_industry(df, industries): 
    return df[df["industry"].str.lower().isin([i.lower() for i in industries])].copy() if industries else df

def filter_by_location(df, locations):
    return df[df["location"].str.lower().isin([l.lower() for l in locations])].copy() if locations else df

def filter_by_experience(df, levels):
    return df[df["experience_level"].str.lower().isin([l.lower() for l in levels])].copy() if levels else df

def filter_by_salary(df, min_s=None, max_s=None, col="avg_salary"):
    if min_s: df = df[df[col] >= min_s]
    if max_s: df = df[df[col] <= max_s]
    return df

def filter_by_skill(df, skills):
    for s in skills: df = df[df["required_skills"].str.lower().str.contains(s.lower(), na=False)]
    return df

def filter_by_job_title(df, kw):
    return df[df["job_title"].str.lower().str.contains(kw.lower(), na=False)].copy() if kw else df

def apply_all_filters(df, industries=None, locations=None, experience_levels=None,
                      min_salary=None, max_salary=None, skills=None,
                      companies=None, job_title_keyword=None, **kwargs):
    if industries: df = filter_by_industry(df, industries)
    if locations: df = filter_by_location(df, locations)
    if experience_levels: df = filter_by_experience(df, experience_levels)
    if min_salary or max_salary: df = filter_by_salary(df, min_salary, max_salary)
    if skills: df = filter_by_skill(df, skills)
    if job_title_keyword: df = filter_by_job_title(df, job_title_keyword)
    return df

def get_unique_values(df, col): return sorted(df[col].dropna().unique().tolist())

def get_all_skills(df):
    skills = set()
    for row in df["required_skills"].dropna():
        skills.update(s.strip() for s in row.split(";") if s.strip())
    return sorted(skills)