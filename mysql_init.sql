-- 粮食仓储智能感知与安全管控平台 - MySQL 初始化脚本 (无外键/无索引版)
-- 创建数据库
CREATE DATABASE IF NOT EXISTS grain_management DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE grain_management;

-- 1. 粮库表
CREATE TABLE IF NOT EXISTS warehouse (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    capacity FLOAT,
    contact VARCHAR(255)
);

-- 2. 仓位表
CREATE TABLE IF NOT EXISTS bin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    warehouse_id INT,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(100),
    capacity FLOAT,
    status VARCHAR(50) DEFAULT 'normal'
);

-- 3. 粮食批次档案
CREATE TABLE IF NOT EXISTS grain_batch (
    id VARCHAR(100) PRIMARY KEY,
    grain_type VARCHAR(100) NOT NULL,
    origin VARCHAR(255),
    harvest_date DATETIME,
    variety VARCHAR(100),
    weight FLOAT
);

-- 4. 仓位粮食绑定表
CREATE TABLE IF NOT EXISTS bin_grain (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bin_id INT,
    batch_id VARCHAR(100),
    grain_type VARCHAR(100),
    weight FLOAT,
    inbound_date DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 5. 传感器表
CREATE TABLE IF NOT EXISTS sensor (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bin_id INT,
    type VARCHAR(50),
    position VARCHAR(100),
    model VARCHAR(100),
    status VARCHAR(50) DEFAULT 'active'
);

-- 6. 设备表
CREATE TABLE IF NOT EXISTS device (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bin_id INT,
    type VARCHAR(50),
    model VARCHAR(100),
    protocol VARCHAR(50),
    status VARCHAR(50) DEFAULT 'off'
);

-- 7. 温湿度时序数据
CREATE TABLE IF NOT EXISTS env_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    bin_id INT,
    sensor_id INT,
    temperature FLOAT,
    humidity FLOAT
);

-- 8. 气体时序数据
CREATE TABLE IF NOT EXISTS gas_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    bin_id INT,
    sensor_id INT,
    co2_ppm FLOAT,
    ph3_ppm FLOAT
);

-- 9. AI 智能体决策记录
CREATE TABLE IF NOT EXISTS agent_decision (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bin_id INT,
    decision_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    action_type VARCHAR(100),
    plan_json JSON,
    confidence FLOAT,
    status VARCHAR(50),
    reasoning_chain_json JSON
);

-- 10. 系统告警表
CREATE TABLE IF NOT EXISTS alert (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bin_id INT,
    type VARCHAR(100),
    level VARCHAR(50),
    content TEXT,
    source VARCHAR(100),
    status VARCHAR(50) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    handled_at DATETIME
);

-- 11. 溯源事件表
CREATE TABLE IF NOT EXISTS batch_event (
    id INT AUTO_INCREMENT PRIMARY KEY,
    batch_id VARCHAR(100),
    event_type VARCHAR(100),
    event_data_json JSON,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 12. MQTT 边缘遥测原始载荷
CREATE TABLE IF NOT EXISTS mqtt_telemetry (
    id INT AUTO_INCREMENT PRIMARY KEY,
    received_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    driver_id VARCHAR(255) NOT NULL,
    network_type VARCHAR(100),
    topic VARCHAR(512),
    payload JSON NOT NULL,
    INDEX idx_mqtt_driver (driver_id),
    INDEX idx_mqtt_received (received_at)
);

-- ==========================================
-- 初始模拟数据
-- ==========================================

-- 初始粮库
INSERT INTO warehouse (name, location, capacity, contact) VALUES 
('第一储备粮库', '山东省济南市', 5000.0, '张三 13800138000');

-- 初始仓位
INSERT INTO bin (warehouse_id, name, type, capacity, status) VALUES 
(1, '1号仓', '平房仓', 1000.0, 'normal'),
(1, '2号仓', '浅圆仓', 1500.0, 'normal'),
(1, '3号仓', '立筒仓', 2500.0, 'alert');

-- 初始粮食批次
INSERT INTO grain_batch (id, grain_type, origin, harvest_date, variety, weight) VALUES 
('BATCH20260401', '小麦', '河南郑州', '2025-06-15 00:00:00', '郑麦123', 800.0),
('BATCH20260402', '稻谷', '江西南昌', '2025-09-20 00:00:00', '赣晚籼', 1200.0);

-- 绑定粮食到仓位
INSERT INTO bin_grain (bin_id, batch_id, grain_type, weight, inbound_date) VALUES 
(1, 'BATCH20260401', '小麦', 800.0, '2026-04-01 10:00:00'),
(3, 'BATCH20260402', '稻谷', 1200.0, '2026-04-02 14:00:00');

-- 初始化传感器
INSERT INTO sensor (bin_id, type, position, model, status) VALUES 
(1, 'temp_humi', 'center_top', 'DHT22', 'active'),
(1, 'gas', 'center_top', 'MQ-135', 'active'),
(3, 'temp_humi', 'center_mid', 'DHT22', 'active');

-- 初始化设备
INSERT INTO device (bin_id, type, model, protocol, status) VALUES 
(1, 'fan', 'V-100', 'MQTT', 'off'),
(3, 'fan', 'V-100', 'MQTT', 'on');

-- 初始溯源事件
INSERT INTO batch_event (batch_id, event_type, event_data_json, timestamp) VALUES 
('BATCH20260401', 'INBOUND', '{"weight": 800.0, "quality": "Excellent"}', '2026-04-01 09:00:00'),
('BATCH20260401', 'STORAGE_CHECK', '{"temp": 22.5, "humi": 62.1}', '2026-04-05 14:00:00'),
('BATCH20260401', 'DISPOSAL', '{"action": "Ventilation", "duration": "120min"}', '2026-04-10 08:30:00');
