import pandas as pd
import numpy as np
from datetime import datetime

SEED = 42
np.random.seed(SEED)

OUTPUT_EMP = r"d:\Employee Advocacy\data\raw\employee_master_raw.csv"
OUTPUT_ACT = r"d:\Employee Advocacy\data\raw\social_media_activity_raw.csv"
OUTPUT_CAMP = r"d:\Employee Advocacy\data\raw\campaign_mapping_raw.csv"

# ---------- Employee Master ----------
first_names = [
    "Ava", "Liam", "Noah", "Mia", "Olivia", "Ethan", "Sophia", "Isabella",
    "Lucas", "Mason", "Emma", "Amelia", "James", "Benjamin", "Harper", "Evelyn",
    "Elijah", "Aiden", "Aria", "Chloe", "Zoe", "Nora", "Logan", "Henry",
    "Daniel", "Grace", "Lily", "Hannah", "Levi", "Samuel", "Wyatt", "Ella"
]
last_names = [
    "Patel", "Lee", "Garcia", "Johnson", "Nguyen", "Kim", "Martinez", "Singh",
    "Brown", "Davis", "Wilson", "Anderson", "Thomas", "Moore", "Taylor", "Clark",
    "Lewis", "Walker", "Young", "Allen", "King", "Wright", "Scott", "Green"
]

departments = [
    "Marketing", "Sales", "HR", "Engineering", "Finance", "Operations",
    "Customer Success", "Product"
]

department_weights = [0.18, 0.18, 0.08, 0.16, 0.08, 0.10, 0.12, 0.10]

designations = [
    "Associate", "Analyst", "Senior Analyst", "Manager",
    "Senior Manager", "Lead", "Director"
]

designation_weights = [0.18, 0.22, 0.20, 0.18, 0.10, 0.07, 0.05]

locations = [
    "New York, USA", "San Francisco, USA", "Austin, USA", "Chicago, USA",
    "Seattle, USA", "London, UK", "Bangalore, India", "Hyderabad, India"
]

n_employees = 200
employee_ids = [f"E{str(i).zfill(4)}" for i in range(1, n_employees + 1)]

employee_df = pd.DataFrame({
    "employee_id": employee_ids,
    "employee_name": [
        f"{np.random.choice(first_names)} {np.random.choice(last_names)}"
        for _ in range(n_employees)
    ],
    "department": np.random.choice(departments, size=n_employees, p=department_weights),
    "designation": np.random.choice(designations, size=n_employees, p=designation_weights),
    "location": np.random.choice(locations, size=n_employees),
    "joining_date": pd.to_datetime(
        np.random.choice(
            pd.date_range("2018-01-01", "2025-12-01", freq="D"),
            size=n_employees
        )
    ).strftime("%Y-%m-%d")
})

# introduce missing values
missing_loc_idx = np.random.choice(employee_df.index, size=int(0.03 * n_employees), replace=False)
missing_des_idx = np.random.choice(employee_df.index, size=int(0.02 * n_employees), replace=False)
employee_df.loc[missing_loc_idx, "location"] = None
employee_df.loc[missing_des_idx, "designation"] = None

# introduce duplicates
dup_rows = employee_df.sample(3, random_state=SEED)
employee_df = pd.concat([employee_df, dup_rows], ignore_index=True)

# ---------- Social Media Activity ----------
platforms = ["Twitter", "Instagram", "Facebook", "ShareChat"]
platform_weights = [0.30, 0.30, 0.25, 0.15]
platform_variants = {
    "Twitter": ["Twitter", "twitter", "X", "x"],
    "Instagram": ["Instagram", "IG", "Insta", "instagram"],
    "Facebook": ["Facebook", "FB", "Fb", "facebook"],
    "ShareChat": ["ShareChat", "Share Chat", "sharechat"]
}
platform_multiplier = {
    "Twitter": 1.1,
    "Instagram": 1.2,
    "Facebook": 1.0,
    "ShareChat": 0.7
}
platform_base_rate = {
    "Twitter": 0.040,
    "Instagram": 0.070,
    "Facebook": 0.030,
    "ShareChat": 0.050
}

end_date = pd.Timestamp("2026-02-01")
start_date = end_date - pd.Timedelta(days=119)
all_dates = pd.date_range(start_date, end_date, freq="D")

inactive_recent = set(np.random.choice(employee_ids, size=int(0.15 * n_employees), replace=False))

activity_rows = []
for emp_id in employee_ids:
    base_activity = np.random.beta(2.2, 6.0)  # average around 0.27
    for dt in all_dates:
        if emp_id in inactive_recent and dt >= (end_date - pd.Timedelta(days=29)):
            continue
        if np.random.rand() < base_activity:
            n_platforms = 1 if np.random.rand() < 0.7 else 2
            chosen_platforms = list(np.random.choice(platforms, size=n_platforms, replace=False, p=platform_weights))
            for plat in chosen_platforms:
                post_count = max(1, int(np.random.poisson(2)))
                impressions = int(post_count * np.random.randint(200, 2000) * platform_multiplier[plat])
                rate = platform_base_rate[plat] * np.random.uniform(0.8, 1.2)
                engagements = int(impressions * rate)

                like_share_comment = np.random.dirichlet([7, 2, 1])
                likes = int(engagements * like_share_comment[0])
                shares = int(engagements * like_share_comment[1])
                comments = max(0, engagements - likes - shares)

                plat_variant = np.random.choice(platform_variants[plat])

                activity_rows.append({
                    "activity_date": dt.strftime("%Y-%m-%d"),
                    "employee_id": emp_id,
                    "platform": plat_variant,
                    "post_count": post_count,
                    "impressions": impressions,
                    "engagements": engagements,
                    "likes": likes,
                    "shares": shares,
                    "comments": comments
                })

activity_df = pd.DataFrame(activity_rows)

# introduce missing values
for col in ["impressions", "engagements", "platform"]:
    miss_idx = np.random.choice(activity_df.index, size=int(0.005 * len(activity_df)), replace=False)
    activity_df.loc[miss_idx, col] = None

# introduce duplicates
if len(activity_df) > 0:
    dup_act = activity_df.sample(int(0.005 * len(activity_df)), random_state=SEED)
    activity_df = pd.concat([activity_df, dup_act], ignore_index=True)

# ---------- Campaign Mapping ----------
campaigns = [
    ("CAMP01", "Product Launch Q4", "2025-10-10", "2025-11-05"),
    ("CAMP02", "Holiday Hiring Drive", "2025-11-20", "2025-12-15"),
    ("CAMP03", "CSR Volunteering Week", "2025-12-01", "2025-12-10"),
    ("CAMP04", "New Year Roadmap", "2026-01-05", "2026-01-25"),
    ("CAMP05", "Partner Webinar Series", "2025-10-20", "2025-11-30"),
    ("CAMP06", "Employee Stories", "2026-01-15", "2026-02-01")
]

campaign_rows = []
for camp_id, camp_name, start_dt, end_dt in campaigns:
    camp_emps = np.random.choice(employee_ids, size=np.random.randint(60, 121), replace=False)
    for emp_id in camp_emps:
        plat = np.random.choice(platforms, p=platform_weights)
        plat_variant = np.random.choice(platform_variants[plat])
        campaign_rows.append({
            "campaign_id": camp_id,
            "campaign_name": camp_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "employee_id": emp_id,
            "platform": plat_variant
        })

campaign_df = pd.DataFrame(campaign_rows)

# introduce missing values
miss_idx = np.random.choice(campaign_df.index, size=int(0.005 * len(campaign_df)), replace=False)
campaign_df.loc[miss_idx, "platform"] = None

# introduce duplicates
dup_camp = campaign_df.sample(int(0.005 * len(campaign_df)), random_state=SEED)
campaign_df = pd.concat([campaign_df, dup_camp], ignore_index=True)

# Write raw CSVs
employee_df.to_csv(OUTPUT_EMP, index=False)
activity_df.to_csv(OUTPUT_ACT, index=False)
campaign_df.to_csv(OUTPUT_CAMP, index=False)

print("Generated:")
print(OUTPUT_EMP)
print(OUTPUT_ACT)
print(OUTPUT_CAMP)
