-- MySQL 8+ schema for Employee Advocacy & Productivity Analytics

CREATE TABLE IF NOT EXISTS employee_master_raw (
    employee_id VARCHAR(20),
    employee_name VARCHAR(100),
    department VARCHAR(50),
    designation VARCHAR(50),
    location VARCHAR(80),
    joining_date VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS social_media_activity_raw (
    activity_date VARCHAR(20),
    employee_id VARCHAR(20),
    platform VARCHAR(30),
    post_count VARCHAR(20),
    impressions VARCHAR(20),
    engagements VARCHAR(20),
    likes VARCHAR(20),
    shares VARCHAR(20),
    comments VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS campaign_mapping_raw (
    campaign_id VARCHAR(20),
    campaign_name VARCHAR(100),
    start_date VARCHAR(20),
    end_date VARCHAR(20),
    employee_id VARCHAR(20),
    platform VARCHAR(30)
);
