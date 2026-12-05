CREATE DATABASE IF NOT EXISTS stormguardai;
USE stormguardai;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(20) DEFAULT 'user',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS weather_data (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  location_name VARCHAR(255) NOT NULL,
  latitude DOUBLE NOT NULL,
  longitude DOUBLE NOT NULL,
  temperature DOUBLE NOT NULL,
  humidity DOUBLE NOT NULL,
  rainfall DOUBLE NOT NULL,
  wind_speed DOUBLE NOT NULL,
  pressure DOUBLE NOT NULL,
  `condition` VARCHAR(120) NOT NULL,
  fetched_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS predictions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  weather_data_id INT NULL,
  location_name VARCHAR(255) NOT NULL,
  risk_percentage DOUBLE NOT NULL,
  risk_level VARCHAR(20) NOT NULL,
  model_name VARCHAR(80) DEFAULT 'RandomForest',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (weather_data_id) REFERENCES weather_data(id)
);

CREATE TABLE IF NOT EXISTS alerts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  prediction_id INT NULL,
  title VARCHAR(255) NOT NULL,
  message TEXT NOT NULL,
  shelter_name VARCHAR(255),
  emergency_contact VARCHAR(120),
  is_read BOOLEAN DEFAULT FALSE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (prediction_id) REFERENCES predictions(id)
);

CREATE TABLE IF NOT EXISTS shelters (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  address VARCHAR(255) NOT NULL,
  latitude DOUBLE NOT NULL,
  longitude DOUBLE NOT NULL,
  capacity INT NULL,
  is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS user_reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  location_name VARCHAR(255) NOT NULL,
  image_path VARCHAR(255),
  description TEXT NOT NULL,
  report_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS emergency_contacts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  label VARCHAR(120) NOT NULL,
  phone_number VARCHAR(30) NOT NULL,
  is_active BOOLEAN DEFAULT TRUE
);

INSERT INTO shelters (name, address, latitude, longitude, capacity, is_active) VALUES
('Central Relief Shelter', 'City Center', 17.3855, 78.4867, 500, TRUE),
('North Community Hall', 'North Zone', 17.42, 78.51, 300, TRUE);

INSERT INTO emergency_contacts (label, phone_number, is_active) VALUES
('Disaster Helpline', '112', TRUE),
('Ambulance', '108', TRUE);
