# Power BI Dashboard Structure

## Data Model (Star Schema)
- **DimEmployee**: `employee_master_clean.csv`
- **DimCampaign**: `campaign_mapping_clean.csv` (use as bridge table to map employees + platforms to campaigns)
- **FactActivity**: `social_media_activity_clean.csv`
- **Agg Tables** (optional for performance): `employee_agg.csv`, `department_agg.csv`, `platform_agg.csv`, `campaign_agg.csv`

Recommended relationships:
- `FactActivity.employee_id` -> `DimEmployee.employee_id` (Many-to-One)
- `FactActivity.platform` -> platform dimension (can be created from `platform_agg.csv`)
- `DimCampaign.employee_id` -> `DimEmployee.employee_id` (Many-to-One)
- `DimCampaign.platform` -> platform dimension

## Core Measures (DAX-ready definitions)
- **Total Employees** = DISTINCTCOUNT(DimEmployee[employee_id])
- **Active Employees (30D)** = DISTINCTCOUNT(FILTER(FactActivity, FactActivity[activity_date] >= MAX(FactActivity[activity_date]) - 29)[employee_id])
- **Participation Rate %** = DIVIDE([Active Employees (30D)], [Total Employees])
- **Total Engagements** = SUM(FactActivity[engagements])
- **Avg Engagement per Employee** = DIVIDE([Total Engagements], [Total Employees])
- **Platform Contribution %** = DIVIDE(SUM(FactActivity[engagements]), CALCULATE(SUM(FactActivity[engagements]), ALL(FactActivity[platform])))
- **Department Productivity Index** = DIVIDE([Total Engagements], [Total Employees]) * [Participation Rate %]

---

# Dashboard 1: Executive Summary
**Purpose**: One-screen leadership view of advocacy scale and impact.

## Visuals
- KPI Cards: Total Employees, Participation Rate %, Total Engagements, Avg Engagement/Employee
- Bar Chart: Platform-wise contribution (% of engagements)
- Line Chart: Engagement trend (daily/weekly)
- Donut: Active vs Inactive employees

## Key Insights
- Participation trend vs business cycles
- Platforms driving the majority of impact
- Engagement momentum over time

## Business Interpretation
- Indicates how effective advocacy adoption is and where to invest.

## Recommended Actions
- Increase enablement in low-participation units
- Double down on top-performing platforms

---

# Dashboard 2: Employee Performance
**Purpose**: Identify top advocates and target coaching opportunities.

## Visuals
- Top 10 Advocates (table with posts, engagements, engagement rate)
- Inactive Employees list (0 posts in last 30 days)
- Scatter plot: Posts vs Engagements (outlier identification)
- Department drill-down slicer

## Key Insights
- Champion employees creating majority impact
- Inactive or low-impact contributors

## Business Interpretation
- Helps leadership recognize top advocates and address non-participation.

## Recommended Actions
- Recognize top advocates (awards, spotlight)
- Provide enablement sessions for inactive users

---

# Dashboard 3: Campaign Analysis
**Purpose**: Compare campaign effectiveness and find underperformers.

## Visuals
- Campaign comparison table (engagements, engagement rate, participation)
- Timeline trend of campaign engagements
- Heatmap: Platform vs Campaign
- Failure detection (bottom quartile campaigns highlighted)

## Key Insights
- Campaigns with poor reach or engagement
- Platform-campaign mismatches

## Business Interpretation
- Helps optimize campaign planning and platform mix.

## Recommended Actions
- Redesign low-performing campaigns (content, timing, incentives)
- Align campaigns to best-performing platforms
