# Employee Advocacy & Productivity Analytics System

A production-ready analytics project designed for L2 Data Analyst interviews. It covers data generation, cleaning, SQL transformations, KPI definitions, analytics, and Power BI-ready outputs.

## Business Context
Organizations encourage employees to share official content on social media. Leadership needs to measure participation, impact, and productivity trends across departments.

## What’s Included
- **Sample datasets (CSV)** with realistic, scalable values and built-in data issues (missing values + duplicates)
- **Python pipeline** for cleaning, normalization, derived metrics, and aggregations
- **PostgreSQL/MySQL SQL scripts** with CTEs, window functions, and KPI queries
- **Power BI dashboard design** (Executive Summary, Employee Performance, Campaign Analysis)
- **Interview prep** assets: 2-minute explanation, architecture diagram, scaling approach, challenges

## Project Structure
```
.
+- data
¦  +- raw
¦  ¦  +- employee_master_raw.csv
¦  ¦  +- social_media_activity_raw.csv
¦  ¦  +- campaign_mapping_raw.csv
¦  +- processed
¦     +- employee_master_clean.csv
¦     +- social_media_activity_clean.csv
¦     +- campaign_mapping_clean.csv
¦     +- employee_agg.csv
¦     +- department_agg.csv
¦     +- platform_agg.csv
¦     +- campaign_agg.csv
+- python
¦  +- generate_data.py
¦  +- clean_transform.py
¦  +- analysis.py
+- sql
¦  +- 01_schema_postgres.sql
¦  +- 01_schema_mysql.sql
¦  +- 02_clean_transform_postgres.sql
¦  +- 02_clean_transform_mysql.sql
¦  +- 03_kpi_queries_postgres.sql
¦  +- 03_kpi_queries_mysql.sql
+- docs
¦  +- dashboards.md
¦  +- interview_prep.md
¦  +- resume_bullets.md
¦  +- figures
+- requirements.txt
```

## Quick Start (Python)
1. Generate sample raw datasets:
   ```bash
   python "python/generate_data.py"
   ```
2. Clean + transform + aggregate:
   ```bash
   python "python/clean_transform.py"
   ```
3. Run analytics and create charts:
   ```bash
   python "python/analysis.py"
   ```

## SQL Usage
1. Load raw CSVs into `*_raw` tables using your DB loader.
2. Run schema + transform scripts for your DB.
3. Execute KPI queries for insights.

## KPIs (Why They Matter)
- **Participation Rate %**: Indicates program adoption and cultural buy-in.
- **Avg Engagement per Employee**: Measures advocacy quality per contributor.
- **Top 10 Advocates**: Identifies champions and internal influencers.
- **Inactive Employees**: Targets enablement and training opportunities.
- **Department Productivity Index**: Normalizes impact by headcount + participation.
- **Platform Contribution %**: Optimizes channel strategy and content allocation.

## Power BI
Refer to `docs/dashboards.md` for dashboard layouts, measures, and storytelling prompts.

## Open-Source Only
No paid APIs or proprietary tools. Built with Python, SQL, and Power BI.
