# 数字孪生面板动态数据接入

将 `DataPanel.vue` 从硬编码数据改造为通过后端 API 动态获取。

## 变更清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `vite.config.ts` | 修改 | 新增 `/api` 代理到 `http://localhost:8000` |
| `src/api/index.ts` | **新建** | API 服务层，封装 6 个后端接口的请求与类型定义 |
| `src/components/DataPanel.vue` | 重写 | 所有数据改为从 API 动态获取 |

## 架构

```
─────────────────                   ─────────────────
DataPanel.vue                       /api/v1/
  ├── 总储量        ←── GET /admin/grain-batch
  ├── 平均温度      ←── GET /bins/live-metrics
  ├── 平均湿度      ←── GET /bins/live-metrics
  ├── CO2/PH3     ←── GET /bins/live-metrics
  ├── 实时预警      ←── GET /alert/list?status=active
  ├── 仓储饱和度    ←── GET /warehouse/list
  ├── 各仓位温湿度  ←── GET /bins/live-metrics
  ├── 分仓储量      ←── GET /admin/grain-batch
  ├── 设备健康度    ←── GET /admin/device
  ├── 设备状态列表  ←── GET /admin/device
  ├── 储粮品种分布  ←── GET /admin/grain-batch
  └── 底部信息栏    ←── 以上多接口汇总
```

Vite 开发服务器将 `/api` 请求代理到后端，无需处理跨域。

## 数据流

1. `onMounted` 时并行请求 6 个 API（`Promise.all`）
2. 数据存入 Vue `ref`，通过 `computed` 计算面板所需的衍生值
3. ECharts 图表在数据就绪后初始化，传入动态数据
4. 数据为空时显示 `--` 占位符，设备列表显示"暂无设备数据"

## 启动方式

```bash
# 前端
cd grain-first
npm run dev                     # http://localhost:5173
```

## API 类型定义

所有接口的请求/响应类型定义在 `src/api/index.ts`，包括：

- `BinLiveMetrics` — 仓位实时指标
- `WarehouseItem` — 粮库基本信息
- `BinDetail` / `BinBasic` — 仓位详情/列表
- `AdminDevice` — 设备状态
- `GrainBatchItem` — 粮食批次
- `AlertItem` — 告警记录
