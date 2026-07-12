-- ==============================================================================
-- MLflow Backend Store Relational Database Schema (PostgreSQL)
-- ==============================================================================

-- Create runs metadata table
CREATE TABLE IF NOT EXISTS runs (
    run_uuid VARCHAR(32) NOT NULL,
    name VARCHAR(250),
    source_type VARCHAR(20),
    source_name VARCHAR(500),
    entry_point_name VARCHAR(50),
    user_id VARCHAR(256),
    status VARCHAR(20),
    start_time BIGINT,
    end_time BIGINT,
    source_version VARCHAR(50),
    lifecycle_stage VARCHAR(20),
    artifact_uri VARCHAR(500),
    experiment_id INTEGER NOT NULL,
    CONSTRAINT runs_pk PRIMARY KEY (run_uuid)
);

-- Create experiment metadata table
CREATE TABLE IF NOT EXISTS experiments (
    experiment_id SERIAL,
    name VARCHAR(250) NOT NULL,
    artifact_location VARCHAR(500),
    lifecycle_stage VARCHAR(20),
    CONSTRAINT experiments_pk PRIMARY KEY (experiment_id),
    CONSTRAINT experiments_name_unique UNIQUE (name)
);
