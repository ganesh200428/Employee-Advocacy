# Interview Prep

## 2-Minute Project Explanation
“I built an Employee Advocacy & Productivity Analytics system that measures how employees amplify company content on social media. The pipeline starts with three datasets: employee master, social activity, and campaign mapping. I generated realistic sample data with missing values and duplicates, then used Python to clean, normalize platform names, derive engagement rates, and build employee, department, platform, and campaign aggregates.

In SQL, I created a PostgreSQL/MySQL pipeline using CTEs, window functions, and ranking to compute KPIs like participation rate, top advocates, and inactive employees. For analytics, I answered key questions such as which department drives the most engagement, which platform performs best, and whether posting frequency correlates with engagement. I also identified underperforming campaigns using quartile thresholds.

Finally, I designed three Power BI dashboards: Executive Summary, Employee Performance, and Campaign Analysis, each with clear insights and action recommendations. The system is scalable for 10,000+ employees by partitioning fact tables by date, using incremental refresh, and materializing aggregates.”

## Architecture Diagram (Text-Based)
```
[Social Media Activity CSV]    [Campaign Mapping CSV]    [Employee Master CSV]
            |                          |                         |
            +-----------+--------------+-------------+-----------+
                        |                            
                [Python Cleaning + Normalization]
                        |
             [Derived Metrics + Aggregations]
                        |
        +---------------+---------------------+
        |               |                     |
 [PostgreSQL/MySQL]  [Processed CSVs]   [Power BI Model]
        |                                     |
   [KPI Queries]                        [Dashboards]
```

## Challenges Faced & Solutions
- **Messy platform values**: Normalized multiple variants (X/Twitter, FB/Facebook) with mapping rules.
- **Duplicates + missing values**: Used deduplication (ROW_NUMBER) and default fills (`Unknown`, 0).
- **Campaign attribution**: Joined activity to campaigns using date ranges + platform match.
- **Inactivity definition**: Computed posts in last 30 days to flag inactive employees.

## Scaling to 10,000+ Employees
- Partition fact tables by `activity_date`.
- Precompute daily aggregates and load only incremental data.
- Use materialized views for campaign/department rollups.
- Add surrogate keys and indexing on `employee_id`, `activity_date`, `platform`.
- Optimize Power BI with aggregation tables and incremental refresh.
