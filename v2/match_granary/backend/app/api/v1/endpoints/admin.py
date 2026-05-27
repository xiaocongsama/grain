from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.db.session import get_db
from app.db.models import Warehouse, Bin, GrainBatch, BinGrain, Sensor, Device

router = APIRouter()

# ================================================================
#  Pydantic Schemas
# ================================================================

class WarehouseCreate(BaseModel):
    name: str
    location: str
    capacity: float
    contact: str

class WarehouseUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    capacity: Optional[float] = None
    contact: Optional[str] = None

class WarehouseOut(WarehouseCreate):
    id: int
    model_config = {"from_attributes": True}


class BinCreate(BaseModel):
    warehouse_id: int
    name: str
    type: str
    capacity: float
    status: str = "normal"

class BinUpdate(BaseModel):
    warehouse_id: Optional[int] = None
    name: Optional[str] = None
    type: Optional[str] = None
    capacity: Optional[float] = None
    status: Optional[str] = None

class BinOut(BinCreate):
    id: int
    model_config = {"from_attributes": True}


class GrainBatchCreate(BaseModel):
    id: str
    grain_type: str
    origin: str
    harvest_date: datetime
    variety: str
    weight: float

class GrainBatchUpdate(BaseModel):
    grain_type: Optional[str] = None
    origin: Optional[str] = None
    harvest_date: Optional[datetime] = None
    variety: Optional[str] = None
    weight: Optional[float] = None

class GrainBatchOut(GrainBatchCreate):
    model_config = {"from_attributes": True}


class BinGrainCreate(BaseModel):
    bin_id: int
    batch_id: str
    grain_type: str
    weight: float

class BinGrainOut(BinGrainCreate):
    id: int
    inbound_date: datetime
    model_config = {"from_attributes": True}


class SensorCreate(BaseModel):
    bin_id: int
    type: str
    position: str
    model: str
    status: str = "active"

class SensorUpdate(BaseModel):
    position: Optional[str] = None
    model: Optional[str] = None
    status: Optional[str] = None

class SensorOut(SensorCreate):
    id: int
    model_config = {"from_attributes": True}


class DeviceCreate(BaseModel):
    bin_id: int
    type: str
    model: str
    protocol: str
    status: str = "off"

class DeviceUpdate(BaseModel):
    model: Optional[str] = None
    protocol: Optional[str] = None
    status: Optional[str] = None

class DeviceOut(DeviceCreate):
    id: int
    model_config = {"from_attributes": True}


@router.get("/summary", summary="获取管理后台概览统计")
async def get_admin_summary(db: AsyncSession = Depends(get_db)):
    """获取管理后台首页的统计数据"""
    from sqlalchemy import func
    
    wh_count = await db.scalar(select(func.count(Warehouse.id)))
    bin_count = await db.scalar(select(func.count(Bin.id)))
    batch_count = await db.scalar(select(func.count(GrainBatch.id)))
    sensor_count = await db.scalar(select(func.count(Sensor.id)))
    device_count = await db.scalar(select(func.count(Device.id)))
    
    # 获取报警统计
    from app.db.models import Alert
    active_alerts = await db.scalar(select(func.count(Alert.id)).where(Alert.status == "active"))
    
    return {
        "warehouses": wh_count,
        "bins": bin_count,
        "batches": batch_count,
        "sensors": sensor_count,
        "devices": device_count,
        "active_alerts": active_alerts,
        "system_status": "Healthy",
        "last_sync": datetime.now().isoformat()
    }

# ================================================================
#  Warehouse 粮库管理 (CRUD)
# ================================================================

@router.post("/warehouse", response_model=WarehouseOut, summary="创建粮库")
async def create_warehouse(data: WarehouseCreate, db: AsyncSession = Depends(get_db)):
    obj = Warehouse(**data.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.get("/warehouse", response_model=List[WarehouseOut], summary="查询粮库列表")
async def list_warehouses(db: AsyncSession = Depends(get_db)):
    return (await db.execute(select(Warehouse))).scalars().all()

@router.get("/warehouse/{warehouse_id}", response_model=WarehouseOut, summary="查询单个粮库")
async def get_warehouse(warehouse_id: int, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Warehouse).where(Warehouse.id == warehouse_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    return obj

@router.put("/warehouse/{warehouse_id}", response_model=WarehouseOut, summary="更新粮库")
async def update_warehouse(warehouse_id: int, data: WarehouseUpdate, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Warehouse).where(Warehouse.id == warehouse_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.delete("/warehouse/{warehouse_id}", summary="删除粮库")
async def delete_warehouse(warehouse_id: int, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Warehouse).where(Warehouse.id == warehouse_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    await db.delete(obj)
    await db.commit()
    return {"ok": True}


# ================================================================
#  Bin 仓位管理 (CRUD)
# ================================================================

@router.post("/bin", response_model=BinOut, summary="创建仓位")
async def create_bin(data: BinCreate, db: AsyncSession = Depends(get_db)):
    wh = (await db.execute(select(Warehouse).where(Warehouse.id == data.warehouse_id))).scalar_one_or_none()
    if not wh:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    obj = Bin(**data.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.get("/bin", response_model=List[BinOut], summary="查询仓位列表")
async def list_bins(warehouse_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    q = select(Bin)
    if warehouse_id:
        q = q.where(Bin.warehouse_id == warehouse_id)
    return (await db.execute(q)).scalars().all()

@router.get("/bin/{bin_id}", response_model=BinOut, summary="查询单个仓位")
async def get_bin(bin_id: int, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Bin).where(Bin.id == bin_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Bin not found")
    return obj

@router.put("/bin/{bin_id}", response_model=BinOut, summary="更新仓位")
async def update_bin(bin_id: int, data: BinUpdate, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Bin).where(Bin.id == bin_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Bin not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.delete("/bin/{bin_id}", summary="删除仓位")
async def delete_bin(bin_id: int, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Bin).where(Bin.id == bin_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Bin not found")
    await db.delete(obj)
    await db.commit()
    return {"ok": True}


# ================================================================
#  GrainBatch 批次管理 (入库登记)
# ================================================================

@router.post("/grain-batch", response_model=GrainBatchOut, summary="入库登记 - 添加粮食批次")
async def create_grain_batch(data: GrainBatchCreate, db: AsyncSession = Depends(get_db)):
    existing = (await db.execute(select(GrainBatch).where(GrainBatch.id == data.id))).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Batch ID already exists")
    obj = GrainBatch(**data.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.get("/grain-batch", response_model=List[GrainBatchOut], summary="查询批次列表")
async def list_grain_batches(db: AsyncSession = Depends(get_db)):
    return (await db.execute(select(GrainBatch))).scalars().all()

@router.get("/grain-batch/{batch_id}", response_model=GrainBatchOut, summary="查询单个批次")
async def get_grain_batch(batch_id: str, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(GrainBatch).where(GrainBatch.id == batch_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Grain batch not found")
    return obj

@router.put("/grain-batch/{batch_id}", response_model=GrainBatchOut, summary="更新批次信息")
async def update_grain_batch(batch_id: str, data: GrainBatchUpdate, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(GrainBatch).where(GrainBatch.id == batch_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Grain batch not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.delete("/grain-batch/{batch_id}", summary="删除批次")
async def delete_grain_batch(batch_id: str, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(GrainBatch).where(GrainBatch.id == batch_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Grain batch not found")
    await db.delete(obj)
    await db.commit()
    return {"ok": True}


# ================================================================
#  BinGrain 仓位-粮食绑定
# ================================================================

@router.post("/bin-grain", response_model=BinGrainOut, summary="绑定 - 将粮食批次分配到仓位")
async def bind_grain_to_bin(data: BinGrainCreate, db: AsyncSession = Depends(get_db)):
    bin_obj = (await db.execute(select(Bin).where(Bin.id == data.bin_id))).scalar_one_or_none()
    if not bin_obj:
        raise HTTPException(status_code=404, detail="Bin not found")
    batch_obj = (await db.execute(select(GrainBatch).where(GrainBatch.id == data.batch_id))).scalar_one_or_none()
    if not batch_obj:
        raise HTTPException(status_code=404, detail="Grain batch not found")
    existing = (await db.execute(select(BinGrain).where(BinGrain.bin_id == data.bin_id))).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Bin already has grain, unbind first")
    obj = BinGrain(**data.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.get("/bin-grain", response_model=List[BinGrainOut], summary="查询仓位-粮食绑定列表")
async def list_bin_grains(db: AsyncSession = Depends(get_db)):
    return (await db.execute(select(BinGrain))).scalars().all()

@router.delete("/bin-grain/{bind_id}", summary="解除绑定 - 移除仓位中的粮食")
async def unbind_grain(bind_id: int, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(BinGrain).where(BinGrain.id == bind_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Binding not found")
    await db.delete(obj)
    await db.commit()
    return {"ok": True}


# ================================================================
#  Sensor 传感器管理
# ================================================================

@router.post("/sensor", response_model=SensorOut, summary="添加传感器")
async def create_sensor(data: SensorCreate, db: AsyncSession = Depends(get_db)):
    bin_obj = (await db.execute(select(Bin).where(Bin.id == data.bin_id))).scalar_one_or_none()
    if not bin_obj:
        raise HTTPException(status_code=404, detail="Bin not found")
    obj = Sensor(**data.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.get("/sensor", response_model=List[SensorOut], summary="查询传感器列表")
async def list_sensors(bin_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    q = select(Sensor)
    if bin_id:
        q = q.where(Sensor.bin_id == bin_id)
    return (await db.execute(q)).scalars().all()

@router.put("/sensor/{sensor_id}", response_model=SensorOut, summary="更新传感器")
async def update_sensor(sensor_id: int, data: SensorUpdate, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Sensor).where(Sensor.id == sensor_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Sensor not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.delete("/sensor/{sensor_id}", summary="删除传感器")
async def delete_sensor(sensor_id: int, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Sensor).where(Sensor.id == sensor_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Sensor not found")
    await db.delete(obj)
    await db.commit()
    return {"ok": True}


# ================================================================
#  Device 设备管理 (风机/谷冷机/熏蒸设备)
# ================================================================

@router.post("/device", response_model=DeviceOut, summary="添加设备")
async def create_device(data: DeviceCreate, db: AsyncSession = Depends(get_db)):
    bin_obj = (await db.execute(select(Bin).where(Bin.id == data.bin_id))).scalar_one_or_none()
    if not bin_obj:
        raise HTTPException(status_code=404, detail="Bin not found")
    obj = Device(**data.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.get("/device", response_model=List[DeviceOut], summary="查询设备列表")
async def list_devices(bin_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    q = select(Device)
    if bin_id:
        q = q.where(Device.bin_id == bin_id)
    return (await db.execute(q)).scalars().all()

@router.put("/device/{device_id}", response_model=DeviceOut, summary="更新设备")
async def update_device(device_id: int, data: DeviceUpdate, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Device).where(Device.id == device_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Device not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.delete("/device/{device_id}", summary="删除设备")
async def delete_device(device_id: int, db: AsyncSession = Depends(get_db)):
    obj = (await db.execute(select(Device).where(Device.id == device_id))).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Device not found")
    await db.delete(obj)
    await db.commit()
    return {"ok": True}
