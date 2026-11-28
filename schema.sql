CREATE DATABASE IF NOT EXISTS smart_weather
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE smart_weather;

CREATE TABLE IF NOT EXISTS users (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(60) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('admin','viewer') NOT NULL DEFAULT 'viewer',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  failed_logins TINYINT UNSIGNED NOT NULL DEFAULT 0,
  locked_until DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  UNIQUE KEY uq_username (username)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS locations (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  latitude DECIMAL(8,5) NOT NULL,
  longitude DECIMAL(8,5) NOT NULL,
  timezone VARCHAR(60) NOT NULL DEFAULT 'UTC',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  UNIQUE KEY uq_location_coordinates (latitude, longitude)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS data_sources (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  source_type VARCHAR(30) NOT NULL,
  priority SMALLINT UNSIGNED NOT NULL DEFAULT 100,
  attribution_url VARCHAR(500),
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP())
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS observations (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  location_id BIGINT UNSIGNED NOT NULL,
  source_id BIGINT UNSIGNED NOT NULL,
  observed_at DATETIME NOT NULL,
  temperature_c DECIMAL(6,2),
  humidity_percent DECIMAL(5,2),
  pressure_hpa DECIMAL(7,2),
  wind_speed_kmh DECIMAL(7,2),
  wind_direction_deg DECIMAL(6,2),
  precipitation_mm DECIMAL(8,2),
  precip_period_minutes SMALLINT UNSIGNED,
  quality_flag TINYINT UNSIGNED NOT NULL DEFAULT 0,
  ingested_at DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  CONSTRAINT fk_obs_location FOREIGN KEY (location_id) REFERENCES locations(id),
  CONSTRAINT fk_obs_source FOREIGN KEY (source_id) REFERENCES data_sources(id),
  UNIQUE KEY uq_observation (location_id, source_id, observed_at),
  INDEX idx_observation_time (location_id, observed_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS model_versions (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  model_name VARCHAR(120) NOT NULL,
  version VARCHAR(40) NOT NULL,
  model_type ENUM('baseline','ml','provider_nwp','ml_corrected_nwp') NOT NULL,
  feature_set_version VARCHAR(40),
  trained_at DATETIME,
  training_data_start DATETIME,
  training_data_end DATETIME,
  is_active BOOLEAN NOT NULL DEFAULT FALSE,
  notes VARCHAR(500),
  UNIQUE KEY uq_model_version (model_name, version)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS forecasts (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  location_id BIGINT UNSIGNED NOT NULL,
  model_version_id BIGINT UNSIGNED NOT NULL,
  issued_at DATETIME NOT NULL,
  valid_at DATETIME NOT NULL,
  lead_minutes INT GENERATED ALWAYS AS (TIMESTAMPDIFF(MINUTE, issued_at, valid_at)) STORED,
  temperature_c DECIMAL(6,2),
  humidity_percent DECIMAL(5,2),
  wind_speed_kmh DECIMAL(7,2),
  precipitation_probability DECIMAL(5,4),
  precipitation_mm DECIMAL(8,2),
  CONSTRAINT fk_forecast_location FOREIGN KEY (location_id) REFERENCES locations(id),
  CONSTRAINT fk_forecast_model FOREIGN KEY (model_version_id) REFERENCES model_versions(id),
  CONSTRAINT chk_forecast_order CHECK (valid_at > issued_at),
  UNIQUE KEY uq_forecast (location_id, model_version_id, issued_at, valid_at),
  INDEX idx_forecast_valid (location_id, valid_at),
  INDEX idx_forecast_issued (location_id, issued_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS daily_forecasts (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  location_id BIGINT UNSIGNED NOT NULL,
  model_version_id BIGINT UNSIGNED NOT NULL,
  issued_at DATETIME NOT NULL,
  valid_date DATE NOT NULL,
  temp_min_c DECIMAL(6,2),
  temp_max_c DECIMAL(6,2),
  precipitation_sum_mm DECIMAL(8,2),
  precipitation_probability_max DECIMAL(5,4),
  CONSTRAINT fk_daily_location FOREIGN KEY (location_id) REFERENCES locations(id),
  CONSTRAINT fk_daily_model FOREIGN KEY (model_version_id) REFERENCES model_versions(id),
  UNIQUE KEY uq_daily_forecast (location_id, model_version_id, issued_at, valid_date)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS model_metrics (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  model_version_id BIGINT UNSIGNED NOT NULL,
  baseline_model_version_id BIGINT UNSIGNED,
  location_id BIGINT UNSIGNED NOT NULL,
  eval_split ENUM('validation','test','live') NOT NULL,
  target_variable VARCHAR(60) NOT NULL,
  horizon_hours INT UNSIGNED NOT NULL,
  evaluation_start DATETIME NOT NULL,
  evaluation_end DATETIME NOT NULL,
  sample_count INT UNSIGNED NOT NULL,
  mae DECIMAL(10,4),
  rmse DECIMAL(10,4),
  bias DECIMAL(10,4),
  skill_score DECIMAL(8,5),
  brier_score DECIMAL(8,5),
  UNIQUE KEY uq_metric (model_version_id, baseline_model_version_id, location_id, eval_split, target_variable, horizon_hours),
  CONSTRAINT fk_metric_model FOREIGN KEY (model_version_id) REFERENCES model_versions(id),
  CONSTRAINT fk_metric_baseline FOREIGN KEY (baseline_model_version_id) REFERENCES model_versions(id),
  CONSTRAINT fk_metric_location FOREIGN KEY (location_id) REFERENCES locations(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS weather_alerts (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  location_id BIGINT UNSIGNED NOT NULL,
  title VARCHAR(160) NOT NULL,
  severity ENUM('info','warning','severe') NOT NULL,
  description VARCHAR(1000),
  issued_at DATETIME NOT NULL DEFAULT (UTC_TIMESTAMP()),
  expires_at DATETIME,
  status ENUM('active','expired','cleared') NOT NULL DEFAULT 'active',
  CONSTRAINT fk_alert_location FOREIGN KEY (location_id) REFERENCES locations(id),
  INDEX idx_alert_status (location_id, status, issued_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS job_runs (
  id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  job_name VARCHAR(100) NOT NULL,
  status ENUM('running','success','failed') NOT NULL,
  started_at DATETIME NOT NULL,
  finished_at DATETIME,
  records_in INT UNSIGNED,
  records_out INT UNSIGNED,
  error_message VARCHAR(1000),
  INDEX idx_job_run (job_name, started_at)
) ENGINE=InnoDB;
