import asyncio
from datetime import datetime
from app.db.session import engine, async_session
from app.db.models import Base, Warehouse, Bin, BinGrain, Sensor, Device, GrainBatch, BatchEvent

async def init_db():
    async with engine.begin() as conn:
        # Import models here to ensure they are registered
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        # 1. Create Warehouse
        w1 = Warehouse(name="第一储备粮库", location="山东省济南市", capacity=5000.0, contact="张三 13800138000")
        session.add(w1)
        await session.flush()

        # 2. Create Bins
        b1 = Bin(warehouse_id=w1.id, name="1号仓", type="平房仓", capacity=1000.0, status="normal")
        b2 = Bin(warehouse_id=w1.id, name="2号仓", type="浅圆仓", capacity=1500.0, status="normal")
        b3 = Bin(warehouse_id=w1.id, name="3号仓", type="立筒仓", capacity=2500.0, status="alert")
        session.add_all([b1, b2, b3])
        await session.flush()

        # 3. Create Grain Batches
        batch1 = GrainBatch(id="BATCH20260401", grain_type="小麦", origin="河南郑州", harvest_date=datetime(2025, 6, 15), variety="郑麦123", weight=800.0)
        batch2 = GrainBatch(id="BATCH20260402", grain_type="稻谷", origin="江西南昌", harvest_date=datetime(2025, 9, 20), variety="赣晚籼", weight=1200.0)
        session.add_all([batch1, batch2])
        await session.flush()

        # 4. Bind Grain to Bins
        bg1 = BinGrain(bin_id=b1.id, batch_id=batch1.id, grain_type="小麦", weight=800.0, inbound_date=datetime(2026, 4, 1))
        bg2 = BinGrain(bin_id=b3.id, batch_id=batch2.id, grain_type="稻谷", weight=1200.0, inbound_date=datetime(2026, 4, 2))
        session.add_all([bg1, bg2])

        # 5. Create Sensors
        s1 = Sensor(bin_id=b1.id, type="temp_humi", position="center_top", model="DHT22", status="active")
        s2 = Sensor(bin_id=b1.id, type="gas", position="center_top", model="MQ-135", status="active")
        s3 = Sensor(bin_id=b3.id, type="temp_humi", position="center_mid", model="DHT22", status="active")
        session.add_all([s1, s2, s3])

        # 6. Create Devices
        d1 = Device(bin_id=b1.id, type="fan", model="V-100", protocol="MQTT", status="off")
        d2 = Device(bin_id=b3.id, type="fan", model="V-100", protocol="MQTT", status="on")
        session.add_all([d1, d2])

        # 7. Add Traceability Events
        e1 = BatchEvent(batch_id=batch1.id, event_type="INBOUND", timestamp=datetime(2026, 4, 1, 9, 0, 0), event_data_json={"weight": 800.0, "quality": "Excellent"})
        e2 = BatchEvent(batch_id=batch1.id, event_type="STORAGE_CHECK", timestamp=datetime(2026, 4, 5, 14, 0, 0), event_data_json={"temp": 22.5, "humi": 62.1})
        e3 = BatchEvent(batch_id=batch1.id, event_type="DISPOSAL", timestamp=datetime(2026, 4, 10, 8, 30, 0), event_data_json={"action": "Ventilation", "duration": "120min"})
        session.add_all([e1, e2, e3])

        await session.commit()

if __name__ == "__main__":
    asyncio.run(init_db())
