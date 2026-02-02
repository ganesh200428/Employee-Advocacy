-- PostgreSQL schema for Employee Advocacy & Productivity Analytics

CREATE TABLE IF NOT EXISTS employee_master_raw (
    employee_id TEXT,
    employee_name TEXT,
    department TEXT,
    designation TEXT,
    location TEXT,
    joining_date TEXT
);

CREATE TABLE IF NOT EXISTS social_media_activity_raw (
    activity_date TEXT,
    employee_id TEXT,
    platform TEXT,
    post_count TEXT,
    impressions TEXT,
    engagements TEXT,
    likes TEXT,
    shares TEXT,
    comments TEXT
);

CREATE TABLE IF NOT EXISTS campaign_mapping_raw (
    campaign_id TEXT,
    campaign_name TEXT,
    start_date TEXT,
    end_date TEXT,
    employee_id TEXT,
    platform TEXT
);
