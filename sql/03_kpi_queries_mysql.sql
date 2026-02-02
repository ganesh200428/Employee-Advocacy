-- MySQL 8+ KPI + analytics queries

-- Participation Rate %
SELECT
    ROUND(100 * SUM(CASE WHEN activity_flag = 'Active' THEN 1 ELSE 0 END) / COUNT(*), 2) AS participation_rate_pct
FROM employee_agg;

-- Avg Engagement per Employee
SELECT
    ROUND(SUM(total_engagements) / COUNT(*), 2) AS avg_engagement_per_employee
FROM employee_agg;

-- Top 10 Advocates (ranked)
SELECT *
FROM (
    SELECT
        employee_id,
        employee_name,
        department,
        total_posts,
        total_engagements,
        DENSE_RANK() OVER (ORDER BY total_engagements DESC) AS engagement_rank
    FROM employee_agg
) r
WHERE engagement_rank <= 10
ORDER BY engagement_rank, total_engagements DESC;

-- Inactive Employees (0 posts in last 30 days)
SELECT
    employee_id,
    employee_name,
    department,
    posts_last_30
FROM employee_agg
WHERE posts_last_30 = 0
ORDER BY department, employee_id;

-- Department Productivity Index
SELECT
    department,
    department_productivity_index
FROM department_agg
ORDER BY department_productivity_index DESC;

-- Platform Contribution %
SELECT
    platform,
    total_engagements,
    ROUND(100 * total_engagements / SUM(total_engagements) OVER (), 2) AS contribution_pct
FROM platform_agg
ORDER BY contribution_pct DESC;

-- Analytical Questions
-- 1) Which department contributes highest engagement?
SELECT department, total_engagements
FROM department_agg
ORDER BY total_engagements DESC
LIMIT 1;

-- 2) Who are the top 5 employee advocates?
SELECT employee_id, employee_name, department, total_posts, total_engagements
FROM employee_agg
ORDER BY total_engagements DESC, total_posts DESC
LIMIT 5;

-- 3) Which platform performs best for advocacy?
SELECT platform, total_engagements, avg_engagement_rate
FROM platform_agg
ORDER BY avg_engagement_rate DESC, total_engagements DESC
LIMIT 1;

-- 4) Correlation between posting frequency & engagement (manual Pearson)
SELECT
    (COUNT(*) * SUM(total_posts * total_engagements) - SUM(total_posts) * SUM(total_engagements)) /
    SQRT((COUNT(*) * SUM(total_posts * total_posts) - POW(SUM(total_posts), 2)) *
         (COUNT(*) * SUM(total_engagements * total_engagements) - POW(SUM(total_engagements), 2)))
    AS post_engagement_corr
FROM employee_agg;

-- 5) Which campaigns failed and why? (bottom quartile on rate + posts + participation)
WITH ranked AS (
    SELECT
        c.*,
        NTILE(4) OVER (ORDER BY avg_engagement_rate) AS rate_q,
        NTILE(4) OVER (ORDER BY total_posts) AS posts_q,
        NTILE(4) OVER (ORDER BY participating_employees) AS part_q
    FROM campaign_agg c
)
SELECT
    campaign_id,
    campaign_name,
    avg_engagement_rate,
    total_posts,
    participating_employees,
    'Low participation + low engagement' AS failure_reason
FROM ranked
WHERE rate_q = 1 AND posts_q = 1 AND part_q = 1
ORDER BY avg_engagement_rate ASC;
