-- MySQL 8+ cleaning + transformation pipeline

DROP TABLE IF EXISTS employee_master_clean;
DROP TABLE IF EXISTS social_media_activity_clean;
DROP TABLE IF EXISTS campaign_mapping_clean;
DROP TABLE IF EXISTS employee_agg;
DROP TABLE IF EXISTS department_agg;
DROP TABLE IF EXISTS platform_agg;
DROP TABLE IF EXISTS campaign_agg;

-- 1) Employee master clean (dedupe + fill missing)
CREATE TABLE employee_master_clean AS
WITH dedup AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY employee_id) AS rn
    FROM employee_master_raw
)
SELECT
    employee_id,
    NULLIF(TRIM(employee_name), '') AS employee_name,
    NULLIF(TRIM(department), '') AS department,
    COALESCE(NULLIF(TRIM(designation), ''), 'Unknown') AS designation,
    COALESCE(NULLIF(TRIM(location), ''), 'Unknown') AS location,
    STR_TO_DATE(joining_date, '%Y-%m-%d') AS joining_date
FROM dedup
WHERE rn = 1
  AND employee_id IS NOT NULL
  AND NULLIF(TRIM(employee_name), '') IS NOT NULL;

-- 2) Social media activity clean (dedupe + normalize + derived)
CREATE TABLE social_media_activity_clean AS
WITH dedup AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY activity_date, employee_id, platform, post_count, impressions, engagements, likes, shares, comments
               ORDER BY activity_date
           ) AS rn
    FROM social_media_activity_raw
),
normalized AS (
    SELECT
        STR_TO_DATE(activity_date, '%Y-%m-%d') AS activity_date,
        TRIM(employee_id) AS employee_id,
        CASE
            WHEN LOWER(TRIM(platform)) IN ('twitter', 'x') THEN 'Twitter'
            WHEN LOWER(TRIM(platform)) IN ('instagram', 'ig', 'insta') THEN 'Instagram'
            WHEN LOWER(TRIM(platform)) IN ('facebook', 'fb') THEN 'Facebook'
            WHEN LOWER(TRIM(platform)) IN ('sharechat', 'share chat') THEN 'ShareChat'
            ELSE 'Other'
        END AS platform,
        CAST(COALESCE(NULLIF(post_count, ''), '0') AS UNSIGNED) AS post_count,
        CAST(COALESCE(NULLIF(impressions, ''), '0') AS UNSIGNED) AS impressions,
        CAST(COALESCE(NULLIF(engagements, ''), '0') AS UNSIGNED) AS engagements,
        CAST(COALESCE(NULLIF(likes, ''), '0') AS UNSIGNED) AS likes,
        CAST(COALESCE(NULLIF(shares, ''), '0') AS UNSIGNED) AS shares,
        CAST(COALESCE(NULLIF(comments, ''), '0') AS UNSIGNED) AS comments
    FROM dedup
    WHERE rn = 1
)
SELECT
    activity_date,
    employee_id,
    platform,
    post_count,
    impressions,
    engagements,
    likes,
    shares,
    comments,
    CASE WHEN impressions > 0 THEN engagements / impressions ELSE 0 END AS engagement_rate,
    CASE WHEN post_count > 0 THEN 'Active' ELSE 'Inactive' END AS activity_flag
FROM normalized
WHERE activity_date IS NOT NULL
  AND employee_id IS NOT NULL;

-- 3) Campaign mapping clean (dedupe + normalize)
CREATE TABLE campaign_mapping_clean AS
WITH dedup AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY campaign_id, employee_id, platform, start_date, end_date
               ORDER BY campaign_id
           ) AS rn
    FROM campaign_mapping_raw
)
SELECT
    TRIM(campaign_id) AS campaign_id,
    NULLIF(TRIM(campaign_name), '') AS campaign_name,
    STR_TO_DATE(start_date, '%Y-%m-%d') AS start_date,
    STR_TO_DATE(end_date, '%Y-%m-%d') AS end_date,
    TRIM(employee_id) AS employee_id,
    CASE
        WHEN LOWER(TRIM(platform)) IN ('twitter', 'x') THEN 'Twitter'
        WHEN LOWER(TRIM(platform)) IN ('instagram', 'ig', 'insta') THEN 'Instagram'
        WHEN LOWER(TRIM(platform)) IN ('facebook', 'fb') THEN 'Facebook'
        WHEN LOWER(TRIM(platform)) IN ('sharechat', 'share chat') THEN 'ShareChat'
        ELSE 'Other'
    END AS platform
FROM dedup
WHERE rn = 1
  AND campaign_id IS NOT NULL
  AND employee_id IS NOT NULL
  AND start_date IS NOT NULL
  AND end_date IS NOT NULL;

-- 4) Aggregations
CREATE TABLE employee_agg AS
WITH act_30 AS (
    SELECT *
    FROM social_media_activity_clean
    WHERE activity_date >= DATE_SUB((SELECT MAX(activity_date) FROM social_media_activity_clean), INTERVAL 29 DAY)
),
posts_30 AS (
    SELECT employee_id, SUM(post_count) AS posts_last_30
    FROM act_30
    GROUP BY employee_id
)
SELECT
    e.employee_id,
    e.employee_name,
    e.department,
    e.designation,
    e.location,
    e.joining_date,
    COALESCE(SUM(a.post_count), 0) AS total_posts,
    COALESCE(SUM(a.impressions), 0) AS total_impressions,
    COALESCE(SUM(a.engagements), 0) AS total_engagements,
    COALESCE(COUNT(DISTINCT a.activity_date), 0) AS active_days,
    MAX(a.activity_date) AS last_activity_date,
    COALESCE(p.posts_last_30, 0) AS posts_last_30,
    CASE WHEN COALESCE(SUM(a.impressions), 0) > 0 THEN SUM(a.engagements) / SUM(a.impressions) ELSE 0 END AS avg_engagement_rate,
    CASE WHEN COALESCE(p.posts_last_30, 0) > 0 THEN 'Active' ELSE 'Inactive' END AS activity_flag
FROM employee_master_clean e
LEFT JOIN social_media_activity_clean a ON e.employee_id = a.employee_id
LEFT JOIN posts_30 p ON e.employee_id = p.employee_id
GROUP BY e.employee_id, e.employee_name, e.department, e.designation, e.location, e.joining_date, p.posts_last_30;

CREATE TABLE department_agg AS
WITH active_counts AS (
    SELECT department, COUNT(*) AS active_employees
    FROM employee_agg
    WHERE activity_flag = 'Active'
    GROUP BY department
),
emp_counts AS (
    SELECT department, COUNT(*) AS total_employees
    FROM employee_master_clean
    GROUP BY department
)
SELECT
    e.department,
    COALESCE(SUM(a.post_count), 0) AS total_posts,
    COALESCE(SUM(a.impressions), 0) AS total_impressions,
    COALESCE(SUM(a.engagements), 0) AS total_engagements,
    COALESCE(ac.active_employees, 0) AS active_employees,
    COALESCE(ec.total_employees, 0) AS total_employees,
    CASE WHEN COALESCE(ec.total_employees, 0) > 0 THEN COALESCE(ac.active_employees, 0) / ec.total_employees ELSE 0 END AS participation_rate,
    CASE WHEN COALESCE(SUM(a.impressions), 0) > 0 THEN SUM(a.engagements) / SUM(a.impressions) ELSE 0 END AS avg_engagement_rate,
    CASE
        WHEN COALESCE(ec.total_employees, 0) > 0
        THEN (COALESCE(SUM(a.engagements), 0) / ec.total_employees) *
             (COALESCE(ac.active_employees, 0) / ec.total_employees)
        ELSE 0
    END AS department_productivity_index
FROM employee_master_clean e
LEFT JOIN social_media_activity_clean a ON e.employee_id = a.employee_id
LEFT JOIN active_counts ac ON e.department = ac.department
LEFT JOIN emp_counts ec ON e.department = ec.department
GROUP BY e.department, ac.active_employees, ec.total_employees;

CREATE TABLE platform_agg AS
SELECT
    platform,
    SUM(post_count) AS total_posts,
    SUM(impressions) AS total_impressions,
    SUM(engagements) AS total_engagements,
    CASE WHEN SUM(impressions) > 0 THEN SUM(engagements) / SUM(impressions) ELSE 0 END AS avg_engagement_rate
FROM social_media_activity_clean
GROUP BY platform;

CREATE TABLE campaign_agg AS
SELECT
    c.campaign_id,
    c.campaign_name,
    c.start_date,
    c.end_date,
    SUM(a.post_count) AS total_posts,
    SUM(a.impressions) AS total_impressions,
    SUM(a.engagements) AS total_engagements,
    COUNT(DISTINCT a.employee_id) AS participating_employees,
    CASE WHEN SUM(a.impressions) > 0 THEN SUM(a.engagements) / SUM(a.impressions) ELSE 0 END AS avg_engagement_rate
FROM social_media_activity_clean a
JOIN campaign_mapping_clean c
  ON a.employee_id = c.employee_id
 AND a.platform = c.platform
 AND a.activity_date BETWEEN c.start_date AND c.end_date
GROUP BY c.campaign_id, c.campaign_name, c.start_date, c.end_date;
