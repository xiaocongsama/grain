from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Boolean, Table
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()

class Warehouse(Base):
    __tablename__ = "warehouse"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    location = Column(String)
    capacity = Column(Float)
    contact = Column(String)
    bins = relationship("Bin", back_populates="warehouse")

class Bin(Base):
    __tablename__ = "bin"
    id = Column(Integer, primary_key=True, index=True)
    warehouse_id = Column(Integer, ForeignKey("warehouse.id"))
    name = Column(String)
    type = Column(String)
    capacity = Column(Float)
    status = Column(String) # 'normal', 'alert', 'maintenance'
    warehouse = relationship("Warehouse", back_populates="bins")
    grain_info = relationship("BinGrain", back_populates="bin", uselist=False)
    sensors = relationship("Sensor", back_populates="bin")
    devices = relationship("Device", back_populates="bin")

class BinGrain(Base):
    __tablename__ = "bin_grain"
    id = Column(Integer, primary_key=True, index=True)
    bin_id = Column(Integer, ForeignKey("bin.id"))
    batch_id = Column(String)
    grain_type = Column(String)
    weight = Column(Float)
    inbound_date = Column(DateTime, default=datetime.utcnow)
    bin = relationship("Bin", back_populates="grain_info")

class Sensor(Base):
    __tablename__ = "sensor"
    id = Column(Integer, primary_key=True, index=True)
    bin_id = Column(Integer, ForeignKey("bin.id"))
    type = Column(String) # 'temp_humi', 'gas'
    position = Column(String)
    model = Column(String)
    status = Column(String)
    bin = relationship("Bin", back_populates="sensors")

class Device(Base):
    __tablename__ = "device"
    id = Column(Integer, primary_key=True, index=True)
    bin_id = Column(Integer, ForeignKey("bin.id"))
    type = Column(String) # 'fan', 'fumigation', 'cooling'
    model = Column(String)
    protocol = Column(String)
    status = Column(String) # 'on', 'off', 'error'
    bin = relationship("Bin", back_populates="devices")

class EnvData(Base):
    __tablename__ = "env_data"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    bin_id = Column(Integer, ForeignKey("bin.id"))
    sensor_id = Column(Integer, ForeignKey("sensor.id"))
    temperature = Column(Float)
    humidity = Column(Float)

class GasData(Base):
    __tablename__ = "gas_data"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    bin_id = Column(Integer, ForeignKey("bin.id"))
    sensor_id = Column(Integer, ForeignKey("sensor.id"))
    co2_ppm = Column(Float)
    ph3_ppm = Column(Float)

class AgentDecision(Base):
    __tablename__ = "agent_decision"
    id = Column(Integer, primary_key=True, index=True)
    bin_id = Column(Integer, ForeignKey("bin.id"))
    decision_time = Column(DateTime, default=datetime.utcnow)
    action_type = Column(String)
    plan_json = Column(JSON)
    confidence = Column(Float)
    status = Column(String)
    reasoning_chain_json = Column(JSON)

class Alert(Base):
    __tablename__ = "alert"
    id = Column(Integer, primary_key=True, index=True)
    bin_id = Column(Integer, ForeignKey("bin.id"))
    type = Column(String)
    level = Column(String) # 'info', 'warning', 'critical'
    content = Column(String)
    source = Column(String)
    status = Column(String) # 'active', 'handled'
    created_at = Column(DateTime, default=datetime.utcnow)
    handled_at = Column(DateTime, nullable=True)
    cause = Column(String, nullable=True)
    solution = Column(String, nullable=True)

class GrainBatch(Base):
    __tablename__ = "grain_batch"
    id = Column(String, primary_key=True)
    grain_type = Column(String)
    origin = Column(String)
    harvest_date = Column(DateTime)
    variety = Column(String)
    weight = Column(Float)

class BatchEvent(Base):
    __tablename__ = "batch_event"
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(String, ForeignKey("grain_batch.id"))
    event_type = Column(String)
    event_data_json = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)


class MqttTelemetry(Base):
    """MQTT 上报的原始传感器载荷（粮仓边缘设备 JSON）。"""
    __tablename__ = "mqtt_telemetry"
    id = Column(Integer, primary_key=True, index=True)
    received_at = Column(DateTime, default=datetime.utcnow, index=True)
    driver_id = Column(String, index=True, nullable=False)
    network_type = Column(String, nullable=True)
    topic = Column(String, nullable=True)
    payload = Column(JSON, nullable=False)
