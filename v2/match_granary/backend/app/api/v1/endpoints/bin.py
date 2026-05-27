from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import List

from app.db.session import get_db
from app.db.models import Bin, EnvData, GasData, Warehouse
from app.schemas.bin import BinDetail, BinLiveMetrics, WarehouseList

router = APIRouter()

@router.get("/warehouse/list", response_model=List[WarehouseList])
async def list_warehouses(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Warehouse))
    return result.scalars().all()

@router.get("/warehouse/{warehouse_id}/bins", response_model=List[BinDetail])
async def list_bins(warehouse_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Bin)
        .where(Bin.warehouse_id == warehouse_id)
        .options(
            selectinload(Bin.grain_info),
            selectinload(Bin.sensors),
            selectinload(Bin.devices)
        )
    )
    return result.scalars().all()

@router.get("/bin/{bin_id}", response_model=BinDetail)
async def get_bin(bin_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Bin)
        .where(Bin.id == bin_id)
        .options(
            selectinload(Bin.grain_info),
            selectinload(Bin.sensors),
            selectinload(Bin.devices)
        )
    )
    bin_obj = result.scalars().first()
    if not bin_obj:
        raise HTTPException(status_code=404, detail="Bin not found")
    return bin_obj


@router.get("/bin/{bin_id}/live", response_model=BinLiveMetrics)
async def get_bin_live(bin_id: int, db: AsyncSession = Depends(get_db)):
    b = await db.execute(select(Bin).where(Bin.id == bin_id))
    bin_obj = b.scalars().first()
    if not bin_obj:
        raise HTTPException(status_code=404, detail="Bin not found")

    env = await db.execute(
        select(EnvData)
        .where(EnvData.bin_id == bin_id)
        .order_by(EnvData.timestamp.desc())
        .limit(1)
    )
    gas = await db.execute(
        select(GasData)
        .where(GasData.bin_id == bin_id)
        .order_by(GasData.timestamp.desc())
        .limit(1)
    )
    env_row = env.scalars().first()
    gas_row = gas.scalars().first()

    ts = []
    if env_row and env_row.timestamp:
        ts.append(env_row.timestamp)
    if gas_row and gas_row.timestamp:
        ts.append(gas_row.timestamp)
    updated = max(ts) if ts else None

    return BinLiveMetrics(
        bin_id=bin_id,
        warehouse_id=bin_obj.warehouse_id,
        temperature=env_row.temperature if env_row else None,
        humidity=env_row.humidity if env_row else None,
        co2_ppm=gas_row.co2_ppm if gas_row else None,
        ph3_ppm=gas_row.ph3_ppm if gas_row else None,
        updated_at=updated,
    )


@router.get("/bins/live-metrics", response_model=List[BinLiveMetrics])
async def list_bins_live_metrics(db: AsyncSession = Depends(get_db)):
    bins_r = await db.execute(select(Bin.id, Bin.warehouse_id))
    bins = bins_r.all()
    if not bins:
        return []

    sub_e = (
        select(EnvData.bin_id, func.max(EnvData.timestamp).label("ts"))
        .group_by(EnvData.bin_id)
        .subquery()
    )
    q_env = select(EnvData).join(
        sub_e,
        (EnvData.bin_id == sub_e.c.bin_id)
        & (EnvData.timestamp == sub_e.c.ts),
    )
    env_rows = (await db.execute(q_env)).scalars().all()
    env_by_bin = {e.bin_id: e for e in env_rows}

    sub_g = (
        select(GasData.bin_id, func.max(GasData.timestamp).label("ts"))
        .group_by(GasData.bin_id)
        .subquery()
    )
    q_gas = select(GasData).join(
        sub_g,
        (GasData.bin_id == sub_g.c.bin_id)
        & (GasData.timestamp == sub_g.c.ts),
    )
    gas_rows = (await db.execute(q_gas)).scalars().all()
    gas_by_bin = {g.bin_id: g for g in gas_rows}

    out: list[BinLiveMetrics] = []
    for bid, wid in bins:
        e, g = env_by_bin.get(bid), gas_by_bin.get(bid)
        ts = []
        if e and e.timestamp:
            ts.append(e.timestamp)
        if g and g.timestamp:
            ts.append(g.timestamp)
        out.append(
            BinLiveMetrics(
                bin_id=bid,
                warehouse_id=wid,
                temperature=e.temperature if e else None,
                humidity=e.humidity if e else None,
                co2_ppm=g.co2_ppm if g else None,
                ph3_ppm=g.ph3_ppm if g else None,
                updated_at=max(ts) if ts else None,
            )
        )
    return out
