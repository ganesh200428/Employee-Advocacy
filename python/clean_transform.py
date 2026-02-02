import pandas as pd
import numpy as np

RAW_EMP = r"d:\Employee Advocacy\data\raw\employee_master_raw.csv"
RAW_ACT = r"d:\Employee Advocacy\data\raw\social_media_activity_raw.csv"
RAW_CAMP = r"d:\Employee Advocacy\data\raw\campaign_mapping_raw.csv"

OUT_EMP = r"d:\Employee Advocacy\data\processed\employee_master_clean.csv"
OUT_ACT = r"d:\Employee Advocacy\data\processed\social_media_activity_clean.csv"
OUT_CAMP = r"d:\Employee Advocacy\data\processed\campaign_mapping_clean.csv"

OUT_EMP_AGG = r"d:\Employee Advocacy\data\processed\employee_agg.csv"
OUT_DEPT_AGG = r"d:\Employee Advocacy\data\processed\department_agg.csv"
OUT_PLATFORM_AGG = r"d:\Employee Advocacy\data\processed\platform_agg.csv"
OUT_CAMP_AGG = r"d:\Employee Advocacy\data\processed\campaign_agg.csv"

# ---------- Helpers ----------

def normalize_platform(value):
    if pd.isna(value):
        return "Other"
    v = str(value).strip().lower()
    if v in {"twitter", "x"}:
        return "Twitter"
    if v in {"instagram", "ig", "insta"}:
        return "Instagram"
    if v in {"facebook", "fb"}:
        return "Facebook"
    if v in {"sharechat", "share chat"}:
        return "ShareChat"
    return "Other"

# ---------- Employee Master ----------
emp = pd.read_csv(RAW_EMP)

emp["employee_id"] = emp["employee_id"].astype(str).str.strip()
emp["employee_name"] = emp["employee_name"].astype(str).str.strip()
emp["department"] = emp["department"].astype(str).str.strip().str.title()
emp["designation"] = emp["designation"].astype(str).str.strip().str.title()
emp["location"] = emp["location"].astype(str).str.strip()

emp = emp.dropna(subset=["employee_id", "employee_name"])
emp = emp.drop_duplicates(subset=["employee_id"], keep="first")

emp.loc[emp["designation"].isin(["", "None", "Nan"]), "designation"] = "Unknown"
emp.loc[emp["location"].isin(["", "None", "Nan"]), "location"] = "Unknown"

emp["joining_date"] = pd.to_datetime(emp["joining_date"], errors="coerce").dt.strftime("%Y-%m-%d")

# ---------- Social Media Activity ----------
act = pd.read_csv(RAW_ACT)

act = act.dropna(subset=["employee_id", "activity_date"])

act["employee_id"] = act["employee_id"].astype(str).str.strip()
act["activity_date"] = pd.to_datetime(act["activity_date"], errors="coerce")
act["platform"] = act["platform"].apply(normalize_platform)

for col in ["post_count", "impressions", "engagements", "likes", "shares", "comments"]:
    act[col] = pd.to_numeric(act[col], errors="coerce").fillna(0).astype(int)

act = act.dropna(subset=["activity_date"])
act = act.drop_duplicates()

act["engagement_rate"] = np.where(
    act["impressions"] > 0,
    act["engagements"] / act["impressions"],
    0.0
)
act["activity_flag"] = np.where(act["post_count"] > 0, "Active", "Inactive")

# ---------- Campaign Mapping ----------
camp = pd.read_csv(RAW_CAMP)

camp = camp.dropna(subset=["campaign_id", "employee_id"])

camp["campaign_id"] = camp["campaign_id"].astype(str).str.strip()
camp["campaign_name"] = camp["campaign_name"].astype(str).str.strip()
camp["employee_id"] = camp["employee_id"].astype(str).str.strip()
camp["platform"] = camp["platform"].apply(normalize_platform)

camp["start_date"] = pd.to_datetime(camp["start_date"], errors="coerce")
camp["end_date"] = pd.to_datetime(camp["end_date"], errors="coerce")

camp = camp.dropna(subset=["start_date", "end_date"])
camp = camp.drop_duplicates()

# ---------- Aggregations ----------
end_date = act["activity_date"].max()
window_start = end_date - pd.Timedelta(days=29)

act_30 = act[act["activity_date"] >= window_start]

emp_base = emp[["employee_id", "employee_name", "department", "designation", "location", "joining_date"]]

emp_agg = act.groupby("employee_id").agg(
    total_posts=("post_count", "sum"),
    total_impressions=("impressions", "sum"),
    total_engagements=("engagements", "sum"),
    active_days=("activity_date", lambda x: x.nunique()),
    last_activity_date=("activity_date", "max")
).reset_index()

posts_30 = act_30.groupby("employee_id").agg(posts_last_30=("post_count", "sum")).reset_index()

emp_agg = emp_base.merge(emp_agg, on="employee_id", how="left").merge(posts_30, on="employee_id", how="left")

for col in ["total_posts", "total_impressions", "total_engagements", "active_days", "posts_last_30"]:
    emp_agg[col] = emp_agg[col].fillna(0).astype(int)

emp_agg["avg_engagement_rate"] = np.where(
    emp_agg["total_impressions"] > 0,
    emp_agg["total_engagements"] / emp_agg["total_impressions"],
    0.0
)
emp_agg["activity_flag"] = np.where(emp_agg["posts_last_30"] > 0, "Active", "Inactive")

# Department aggregation
emp_counts = emp.groupby("department").agg(total_employees=("employee_id", "nunique")).reset_index()
active_counts = emp_agg[emp_agg["activity_flag"] == "Active"].groupby("department").agg(
    active_employees=("employee_id", "nunique")
).reset_index()

act_dept = act.merge(emp[["employee_id", "department"]], on="employee_id", how="left")

dept_agg = act_dept.groupby("department").agg(
    total_posts=("post_count", "sum"),
    total_impressions=("impressions", "sum"),
    total_engagements=("engagements", "sum")
).reset_index()

dept_agg = dept_agg.merge(emp_counts, on="department", how="left").merge(active_counts, on="department", how="left")

for col in ["total_posts", "total_impressions", "total_engagements", "active_employees", "total_employees"]:
    dept_agg[col] = dept_agg[col].fillna(0).astype(int)

dept_agg["participation_rate"] = np.where(
    dept_agg["total_employees"] > 0,
    dept_agg["active_employees"] / dept_agg["total_employees"],
    0.0
)

dept_agg["avg_engagement_rate"] = np.where(
    dept_agg["total_impressions"] > 0,
    dept_agg["total_engagements"] / dept_agg["total_impressions"],
    0.0
)

# Simple productivity index: engagement per employee weighted by participation
# This is a scalable metric for benchmarking departments.
dept_agg["department_productivity_index"] = np.where(
    dept_agg["total_employees"] > 0,
    (dept_agg["total_engagements"] / dept_agg["total_employees"]) * dept_agg["participation_rate"],
    0.0
)

# Platform aggregation
platform_agg = act.groupby("platform").agg(
    total_posts=("post_count", "sum"),
    total_impressions=("impressions", "sum"),
    total_engagements=("engagements", "sum")
).reset_index()

platform_agg["avg_engagement_rate"] = np.where(
    platform_agg["total_impressions"] > 0,
    platform_agg["total_engagements"] / platform_agg["total_impressions"],
    0.0
)

# Campaign aggregation
camp_act = act.merge(
    camp,
    on=["employee_id", "platform"],
    how="inner"
)

camp_act = camp_act[(camp_act["activity_date"] >= camp_act["start_date"]) & (camp_act["activity_date"] <= camp_act["end_date"])]

camp_agg = camp_act.groupby(["campaign_id", "campaign_name", "start_date", "end_date"]).agg(
    total_posts=("post_count", "sum"),
    total_impressions=("impressions", "sum"),
    total_engagements=("engagements", "sum"),
    participating_employees=("employee_id", "nunique")
).reset_index()

camp_agg["avg_engagement_rate"] = np.where(
    camp_agg["total_impressions"] > 0,
    camp_agg["total_engagements"] / camp_agg["total_impressions"],
    0.0
)

# ---------- Write outputs ----------
emp.to_csv(OUT_EMP, index=False)
act.assign(activity_date=act["activity_date"].dt.strftime("%Y-%m-%d")).to_csv(OUT_ACT, index=False)

camp_out = camp.copy()
camp_out["start_date"] = camp_out["start_date"].dt.strftime("%Y-%m-%d")
camp_out["end_date"] = camp_out["end_date"].dt.strftime("%Y-%m-%d")
camp_out.to_csv(OUT_CAMP, index=False)

emp_agg.to_csv(OUT_EMP_AGG, index=False)

dept_agg.to_csv(OUT_DEPT_AGG, index=False)
platform_agg.to_csv(OUT_PLATFORM_AGG, index=False)

camp_agg_out = camp_agg.copy()
camp_agg_out["start_date"] = camp_agg_out["start_date"].dt.strftime("%Y-%m-%d")
camp_agg_out["end_date"] = camp_agg_out["end_date"].dt.strftime("%Y-%m-%d")
camp_agg_out.to_csv(OUT_CAMP_AGG, index=False)

print("Cleaned and aggregated datasets created in data/processed")
