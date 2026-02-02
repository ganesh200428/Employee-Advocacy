import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

DATA_DIR = r"d:\Employee Advocacy\data\processed"
FIG_DIR = r"d:\Employee Advocacy\docs\figures"

emp_agg = pd.read_csv(f"{DATA_DIR}\\employee_agg.csv")
Dept = pd.read_csv(f"{DATA_DIR}\\department_agg.csv")
platform_agg = pd.read_csv(f"{DATA_DIR}\\platform_agg.csv")
campaign_agg = pd.read_csv(f"{DATA_DIR}\\campaign_agg.csv")
activity = pd.read_csv(f"{DATA_DIR}\\social_media_activity_clean.csv")

# 1) Department with highest engagement
best_dept = Dept.sort_values("total_engagements", ascending=False).head(1)

# 2) Top 5 advocates
top_advocates = emp_agg.sort_values(["total_engagements", "total_posts"], ascending=False).head(5)

# 3) Best platform
best_platform_by_eng = platform_agg.sort_values("total_engagements", ascending=False).head(1)
best_platform_by_rate = platform_agg.sort_values("avg_engagement_rate", ascending=False).head(1)

# 4) Correlation between posting frequency and engagement
corr = emp_agg[["total_posts", "total_engagements"]].corr().iloc[0, 1]

# 5) Campaigns failed and why
eng_rate_thresh = campaign_agg["avg_engagement_rate"].quantile(0.25)
posts_thresh = campaign_agg["total_posts"].quantile(0.25)
participants_thresh = campaign_agg["participating_employees"].quantile(0.25)

campaign_agg["failed_reason"] = np.where(
    (campaign_agg["avg_engagement_rate"] <= eng_rate_thresh) &
    (campaign_agg["total_posts"] <= posts_thresh) &
    (campaign_agg["participating_employees"] <= participants_thresh),
    "Low participation + low engagement",
    ""
)

failed_campaigns = campaign_agg[campaign_agg["failed_reason"] != ""]

# Print summary
print("Department with highest engagement:")
print(best_dept[["department", "total_engagements"]].to_string(index=False))

print("\nTop 5 employee advocates:")
print(top_advocates[["employee_id", "employee_name", "department", "total_posts", "total_engagements"]].to_string(index=False))

print("\nBest platform by total engagement:")
print(best_platform_by_eng[["platform", "total_engagements"]].to_string(index=False))

print("\nBest platform by engagement rate:")
print(best_platform_by_rate[["platform", "avg_engagement_rate"]].to_string(index=False))

print("\nCorrelation (total_posts vs total_engagements):", round(corr, 3))

print("\nFailed campaigns:")
if failed_campaigns.empty:
    print("None flagged based on current thresholds.")
else:
    print(failed_campaigns[["campaign_id", "campaign_name", "failed_reason"]].to_string(index=False))

# ---------- Visuals ----------
activity["activity_date"] = pd.to_datetime(activity["activity_date"], errors="coerce")

daily = activity.groupby("activity_date").agg(total_engagements=("engagements", "sum")).reset_index()

plt.figure(figsize=(10, 4))
plt.plot(daily["activity_date"], daily["total_engagements"], color="#2F6F9F")
plt.title("Total Engagements Over Time")
plt.xlabel("Date")
plt.ylabel("Engagements")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}\\trend_engagements.png", dpi=150)
plt.close()

plt.figure(figsize=(6, 4))
order = platform_agg.sort_values("total_engagements", ascending=False)
sns.barplot(data=order, x="platform", y="total_engagements", hue="platform", palette="Blues_d", legend=False)
plt.title("Platform Contribution (Engagements)")
plt.xlabel("Platform")
plt.ylabel("Engagements")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}\\platform_contribution.png", dpi=150)
plt.close()

plt.figure(figsize=(6, 4))
sns.regplot(data=emp_agg, x="total_posts", y="total_engagements", scatter_kws={"alpha": 0.5})
plt.title("Posting Frequency vs Engagements")
plt.xlabel("Total Posts")
plt.ylabel("Total Engagements")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}\\posts_vs_engagements.png", dpi=150)
plt.close()

print("\nSaved charts to docs/figures")
