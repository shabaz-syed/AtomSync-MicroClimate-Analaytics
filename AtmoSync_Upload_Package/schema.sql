CREATE DATABASE IF NOT EXISTS atmosync_db;
USE atmosync_db;

CREATE TABLE shipments (
  shipment_id VARCHAR(20) PRIMARY KEY,
  product VARCHAR(50) NOT NULL,
  origin VARCHAR(80) NOT NULL,
  current_destination VARCHAR(80) NOT NULL,
  quantity_kg DECIMAL(12,2) NOT NULL,
  purchase_cost_per_kg DECIMAL(12,2) NOT NULL,
  dispatch_date DATE NOT NULL
);

CREATE TABLE containers (
  container_id VARCHAR(20) PRIMARY KEY,
  shipment_id VARCHAR(20) NOT NULL UNIQUE,
  target_temp_c DECIMAL(5,2) NOT NULL,
  target_humidity_pct DECIMAL(5,2) NOT NULL,
  FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
);

CREATE TABLE temperature_readings (
  reading_id VARCHAR(20) PRIMARY KEY,
  container_id VARCHAR(20) NOT NULL,
  reading_time DATETIME NOT NULL,
  temperature_c DECIMAL(5,2) NOT NULL,
  relative_humidity_pct DECIMAL(5,2) NOT NULL,
  FOREIGN KEY (container_id) REFERENCES containers(container_id)
);

CREATE TABLE market_prices (
  destination VARCHAR(80) PRIMARY KEY,
  selling_price_per_kg DECIMAL(10,2) NOT NULL,
  market_date DATE NOT NULL
);

CREATE TABLE reroute_options (
  route_id INT AUTO_INCREMENT PRIMARY KEY,
  shipment_id VARCHAR(20) NOT NULL,
  destination VARCHAR(80) NOT NULL,
  distance_km DECIMAL(10,2) NOT NULL,
  estimated_hours DECIMAL(10,2) NOT NULL,
  transport_cost_inr DECIMAL(12,2) NOT NULL,
  handling_cost_inr DECIMAL(12,2) NOT NULL,
  FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id),
  UNIQUE (shipment_id, destination)
);
