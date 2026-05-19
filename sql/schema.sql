-- =============================================================================
-- Smart Logistics Management & Analytics Platform
-- MySQL Database Schema
-- =============================================================================

CREATE DATABASE IF NOT EXISTS smart_logistics;
USE smart_logistics;

-- ─── Drop tables (safe re-run) ───────────────────────────────────────────────
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS costs;
DROP TABLE IF EXISTS shipment_tracking;
DROP TABLE IF EXISTS shipments;
DROP TABLE IF EXISTS routes;
DROP TABLE IF EXISTS warehouses;
DROP TABLE IF EXISTS courier_staff;
SET FOREIGN_KEY_CHECKS = 1;

-- ─── courier_staff ───────────────────────────────────────────────────────────
CREATE TABLE courier_staff (
    courier_id   VARCHAR(50)  PRIMARY KEY,
    name         VARCHAR(150) NOT NULL,
    rating       DECIMAL(3,1) NOT NULL,
    vehicle_type VARCHAR(50)  NOT NULL
);

-- ─── routes ──────────────────────────────────────────────────────────────────
CREATE TABLE routes (
    route_id       VARCHAR(50)  PRIMARY KEY,
    origin         VARCHAR(100) NOT NULL,
    destination    VARCHAR(100) NOT NULL,
    distance_km    DECIMAL(10,2) NOT NULL,
    avg_time_hours DECIMAL(5,2)  NOT NULL
);

-- ─── warehouses ──────────────────────────────────────────────────────────────
CREATE TABLE warehouses (
    warehouse_id VARCHAR(50)  PRIMARY KEY,
    city         VARCHAR(100) NOT NULL,
    state        VARCHAR(50)  NOT NULL,
    capacity     INT          NOT NULL
);

-- ─── shipments ───────────────────────────────────────────────────────────────
CREATE TABLE shipments (
    shipment_id   VARCHAR(50)  PRIMARY KEY,
    order_date    DATE         NOT NULL,
    origin        VARCHAR(100) NOT NULL,
    destination   VARCHAR(100) NOT NULL,
    weight        DECIMAL(10,2) NOT NULL,
    courier_id    VARCHAR(50),
    status        VARCHAR(50)  NOT NULL,
    delivery_date DATE         NULL,
    FOREIGN KEY (courier_id) REFERENCES courier_staff(courier_id)
        ON DELETE SET NULL ON UPDATE CASCADE
);

-- ─── shipment_tracking ───────────────────────────────────────────────────────
CREATE TABLE shipment_tracking (
    tracking_id  INT          PRIMARY KEY AUTO_INCREMENT,
    shipment_id  VARCHAR(50)  NOT NULL,
    status       VARCHAR(50)  NOT NULL,
    timestamp    DATETIME     NOT NULL,
    FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- ─── costs ───────────────────────────────────────────────────────────────────
CREATE TABLE costs (
    shipment_id VARCHAR(50)   PRIMARY KEY,
    fuel_cost   DECIMAL(15,2) NOT NULL,
    labor_cost  DECIMAL(15,2) NOT NULL,
    misc_cost   DECIMAL(15,2) NOT NULL,
    FOREIGN KEY (shipment_id) REFERENCES shipments(shipment_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);

-- ─── Indexes for query performance ───────────────────────────────────────────
CREATE INDEX idx_shipments_status       ON shipments(status);
CREATE INDEX idx_shipments_order_date   ON shipments(order_date);
CREATE INDEX idx_shipments_origin       ON shipments(origin);
CREATE INDEX idx_shipments_destination  ON shipments(destination);
CREATE INDEX idx_shipments_courier      ON shipments(courier_id);
CREATE INDEX idx_tracking_shipment      ON shipment_tracking(shipment_id);
CREATE INDEX idx_tracking_timestamp     ON shipment_tracking(timestamp);
CREATE INDEX idx_costs_shipment         ON costs(shipment_id);
