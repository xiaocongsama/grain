<template>
  <div class="data-panel">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-overlay">
      <div class="loading-spinner"></div>
      <span class="loading-text">正在加载数据...</span>
    </div>

    <!-- 顶部标题栏 -->
    <div class="header">
      <dv-border-box-11 title="智慧粮仓数字孪生监控平台" titleWidth="450" :color="['#88ccff', '#ffffff']" backgroundColor="rgba(255, 255, 255, 0.4)">
        <div class="header-content">
          <div class="time">{{ currentTime }}</div>
        </div>
      </dv-border-box-11>
    </div>

    <!-- 左侧数据面板 -->
    <div class="panel left-panel">
      <dv-border-box-13 :color="['#88ccff', '#ffffff']" backgroundColor="rgba(255, 255, 255, 0.5)">
        <div class="panel-inner">
          <div class="panel-title">实时监测数据</div>

          <div class="data-cards">
            <div class="data-card">
              <div class="card-num" style="color: #0369a1;">{{ totalStorage }} <span class="unit">吨</span></div>
              <div class="card-label">总储量</div>
            </div>

            <div class="data-card">
              <div class="card-num" style="color: #be123c;">{{ avgTemperature }} <span class="unit">°C</span></div>
              <div class="card-label">平均温度</div>
            </div>

            <div class="data-card">
              <div class="card-num" style="color: #0369a1;">{{ avgHumidity }} <span class="unit">%</span></div>
              <div class="card-label">平均湿度</div>
            </div>

            <div class="data-card">
              <div class="card-num" style="color: #0d9488;">{{ avgCo2 }} <span class="unit">ppm</span></div>
              <div class="card-label">CO2浓度</div>
            </div>

            <div class="data-card">
              <div class="card-num" style="color: #0284c7;">{{ avgPh3 }} <span class="unit">ppm</span></div>
              <div class="card-label">PH3浓度</div>
            </div>

            <div class="data-card warning-card">
              <div class="card-num" style="color: #e11d48;">{{ warningCount }} <span class="unit">条</span></div>
              <div class="card-label">实时预警</div>
            </div>
          </div>

          <!-- 仓储饱和度 -->
          <div class="chart-container">
            <div class="chart-title-box">
              <dv-decoration-3 style="width:100px;height:20px;" />
              <span class="chart-title">仓储饱和度</span>
            </div>
            <div class="storage-levels">
              <div v-for="s in storageSaturation" :key="s.label" class="storage-item">
                <span class="storage-label">{{ s.label }}</span>
                <dv-percent-pond :config="s.config" style="width:180px;height:20px;" />
              </div>
            </div>
          </div>

          <!-- 温湿度趋势图 -->
          <div class="chart-container">
            <div class="chart-title-box">
              <dv-decoration-3 style="width:100px;height:20px;" />
              <span class="chart-title">各仓位温湿度</span>
            </div>
            <div ref="trendChartRef" class="chart"></div>
          </div>

          <!-- 分仓储量统计 -->
          <div class="chart-container">
            <div class="chart-title-box">
              <dv-decoration-3 style="width:100px;height:20px;" />
              <span class="chart-title">分仓储量统计</span>
            </div>
            <div ref="todayChartRef" class="chart"></div>
          </div>
        </div>
      </dv-border-box-13>
    </div>

    <!-- 右侧数据面板 -->
    <div class="panel right-panel">
      <dv-border-box-13 :color="['#88ccff', '#ffffff']" backgroundColor="rgba(255, 255, 255, 0.5)">
        <div class="panel-inner">
          <div class="panel-title">系统运行分析</div>

          <!-- 能耗统计图 -->
          <div class="chart-container">
            <div class="chart-title-box">
              <dv-decoration-3 style="width:100px;height:20px;" />
              <span class="chart-title">能耗统计 (kWh)</span>
            </div>
            <div ref="energyChartRef" class="chart"></div>
          </div>

          <!-- 设备状态雷达图 -->
          <div class="chart-container">
            <div class="chart-title-box">
              <dv-decoration-3 style="width:100px;height:20px;" />
              <span class="chart-title">设备健康度</span>
            </div>
            <div ref="radarChartRef" class="chart"></div>
          </div>

          <!-- AI 预测概览 -->
          <div class="chart-container">
            <div class="chart-title-box">
              <dv-decoration-3 style="width:100px;height:20px;" />
              <span class="chart-title">AI 风险指数预测</span>
              <span class="ai-badge" :class="aiRiskLevel">{{ aiRiskLabel }}</span>
            </div>
            <div ref="aiRiskChartRef" class="chart"></div>
          </div>

          <!-- AI 预警汇总 -->
          <div class="ai-alert-summary">
            <div class="ai-alert-item critical">
              <span class="ai-alert-count">{{ aiCriticalCount }}</span>
              <span class="ai-alert-label">危急</span>
            </div>
            <div class="ai-alert-item warning">
              <span class="ai-alert-count">{{ aiWarningCount }}</span>
              <span class="ai-alert-label">预警</span>
            </div>
            <div class="ai-alert-item watch">
              <span class="ai-alert-count">{{ aiWatchCount }}</span>
              <span class="ai-alert-label">关注</span>
            </div>
          </div>

          <!-- 设备状态列表 -->
          <div class="device-grid">
            <div v-for="device in deviceList" :key="device.name" class="device-mini-card">
              <div class="device-dot" :class="device.statusClass"></div>
              <div class="device-info">
                <div class="device-name">{{ device.name }}</div>
                <div class="device-status-text">{{ device.status }}</div>
              </div>
            </div>
          </div>

          <!-- 粮仓储量分布 -->
          <div class="chart-container">
            <div class="chart-title-box">
              <dv-decoration-3 style="width:100px;height:20px;" />
              <span class="chart-title">储粮品种分布</span>
            </div>
            <div ref="pieChartRef" class="chart"></div>
          </div>
        </div>
      </dv-border-box-13>
    </div>

    <!-- 底部信息栏 -->
    <div class="footer">
      <div class="footer-glass">
        <div v-for="(item, index) in footerData" :key="index" class="footer-item">
          <span class="footer-label">{{ item.label }}</span>
          <span class="footer-value">{{ item.value }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted, nextTick, computed } from 'vue';
import * as echarts from 'echarts';
import type { ECharts } from 'echarts';
import {
  fetchBinsLiveMetrics, fetchWarehouses, fetchAllBins,
  fetchDevices, fetchGrainBatches, fetchAlerts,
  type BinLiveMetrics, type WarehouseItem, type AdminDevice,
  type GrainBatchItem, type AlertItem,
} from '@/api';
import { useGrainPrediction, type SensorSnapshot } from '@/ai/GrainPredictionEngine';

// ---- 基础状态 ----
const currentTime = ref('');
const loading = ref(true);
let timer: number;

// ---- API 数据 ----
const liveMetrics = ref<BinLiveMetrics[]>([]);
const warehouses = ref<WarehouseItem[]>([]);
const devices = ref<AdminDevice[]>([]);
const grainBatches = ref<GrainBatchItem[]>([]);
const activeAlerts = ref<AlertItem[]>([]);
const allBins = ref<Awaited<ReturnType<typeof fetchAllBins>>>([]);

// ---- AI 预测引擎 ----
const {
  reports: aiReports,
  criticalCount: aiCriticalCount,
  warningCount: aiWarningCount,
  watchCount: aiWatchCount,
  evaluate,
  stopPolling,
} = useGrainPrediction();

function runPrediction() {
  const snapshots: SensorSnapshot[] = liveMetrics.value
    .filter(m => m.temperature != null)
    .map(m => ({
      binId: m.bin_id,
      binName: allBins.value.find(b => b.id === m.bin_id)?.name ?? `仓位${m.bin_id}`,
      temperature: m.temperature!,
      humidity: m.humidity ?? 0,
      co2Ppm: m.co2_ppm ?? 0,
      ph3Ppm: m.ph3_ppm ?? 0,
      timestamp: Date.now(),
    }));
  evaluate(snapshots);
}

// ---- 计算属性：数据卡片 ----
const totalStorage = computed(() => {
  const total = grainBatches.value.reduce((s, b) => s + b.weight, 0);
  return total > 0 ? total.toFixed(0) : '--';
});

const avgTemperature = computed(() => {
  const vals = liveMetrics.value.filter(m => m.temperature != null).map(m => m.temperature!);
  if (!vals.length) return '--';
  return (vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(1);
});

const avgHumidity = computed(() => {
  const vals = liveMetrics.value.filter(m => m.humidity != null).map(m => m.humidity!);
  if (!vals.length) return '--';
  return (vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(1);
});

const avgCo2 = computed(() => {
  const vals = liveMetrics.value.filter(m => m.co2_ppm != null).map(m => m.co2_ppm!);
  if (!vals.length) return '--';
  return (vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(1);
});

const avgPh3 = computed(() => {
  const vals = liveMetrics.value.filter(m => m.ph3_ppm != null).map(m => m.ph3_ppm!);
  if (!vals.length) return '--';
  return (vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(3);
});

const warningCount = computed(() => activeAlerts.value.length + aiCriticalCount.value + aiWarningCount.value);

// 仓储饱和度 — 按仓库计算 (grain_weight / warehouse_capacity)
const storageSaturation = computed(() => {
  const totalGrain = grainBatches.value.reduce((s, b) => s + b.weight, 0);
  return warehouses.value.map((wh) => {
    const pct = wh.capacity > 0 ? Math.round((totalGrain / wh.capacity) * 100) : 0;
    return {
      label: wh.name,
      config: reactive({
        value: pct,
        lineDash: [10, 2],
        colors: ['#00baff', '#3de7c9'],
        textColor: '#1e293b',
      }),
    };
  });
});

// 设备列表
const deviceTypeLabels: Record<string, string> = {
  fan: '通风系统',
  cooling: '温控系统',
  fumigation: '熏蒸系统',
};
const deviceStatusLabels: Record<string, string> = {
  on: '运行中',
  off: '待机中',
  error: '故障',
  active: '正常',
};

const deviceList = computed(() => {
  if (!devices.value.length) {
    return [
      { name: '暂无设备数据', status: '等待接入', statusClass: 'standby' },
    ];
  }
  return devices.value.map(d => ({
    name: deviceTypeLabels[d.type] || d.type,
    status: deviceStatusLabels[d.status] || d.status,
    statusClass: d.status === 'on' || d.status === 'active' ? 'running' : 'standby',
  }));
});

// 底部信息栏
const footerData = computed(() => {
  const activeDeviceCount = devices.value.filter(d => d.status === 'on' || d.status === 'active').length;
  const totalDeviceCount = devices.value.length;
  let systemStatus = '稳定';
  if (aiCriticalCount.value > 0) systemStatus = '危急预警';
  else if (aiWarningCount.value > 0) systemStatus = 'AI预警中';
  else if (activeAlerts.value.length > 0) systemStatus = '预警中';
  return [
    { label: '在线设备', value: `${activeDeviceCount}/${totalDeviceCount}` },
    { label: '粮库数量', value: `${warehouses.value.length}` },
    { label: '仓位数量', value: `${allBins.value.length}` },
    { label: '系统状态', value: systemStatus },
  ];
});

const aiRiskLevel = computed(() => {
  if (aiCriticalCount.value > 0) return 'critical';
  if (aiWarningCount.value > 0) return 'warning';
  if (aiWatchCount.value > 0) return 'watch';
  return 'normal';
});

const aiRiskLabel = computed(() => {
  if (aiCriticalCount.value > 0) return '危急';
  if (aiWarningCount.value > 0) return '预警中';
  if (aiWatchCount.value > 0) return '关注中';
  return '正常';
});

// ---- 图表 refs ----
const trendChartRef = ref<HTMLElement | null>(null);
const todayChartRef = ref<HTMLElement | null>(null);
const radarChartRef = ref<HTMLElement | null>(null);
const pieChartRef = ref<HTMLElement | null>(null);
const energyChartRef = ref<HTMLElement | null>(null);
const aiRiskChartRef = ref<HTMLElement | null>(null);

let trendChart: ECharts | null = null;
let todayChart: ECharts | null = null;
let radarChart: ECharts | null = null;
let pieChart: ECharts | null = null;
let energyChart: ECharts | null = null;
let aiRiskChart: ECharts | null = null;

// ---- 图表初始化 ----
const initTrendChart = () => {
  if (!trendChartRef.value) return;
  trendChart = echarts.init(trendChartRef.value);
  const bins = allBins.value;
  const names = bins.length ? bins.map(b => b.name) : ['1号仓', '2号仓', '3号仓'];
  const temps = bins.map(b => {
    const m = liveMetrics.value.find(l => l.bin_id === b.id);
    return m?.temperature ?? null;
  });
  const humis = bins.map(b => {
    const m = liveMetrics.value.find(l => l.bin_id === b.id);
    return m?.humidity ?? null;
  });
  trendChart.setOption({
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(255,255,255,0.9)', textStyle: { color: '#334155' } },
    legend: { data: ['温度 °C', '湿度 %'], textStyle: { color: '#475569' }, top: 0 },
    grid: { left: '3%', right: '4%', bottom: '3%', top: '20%', containLabel: true },
    xAxis: { type: 'category', data: names, axisLine: { lineStyle: { color: '#cbd5e1' } }, axisLabel: { color: '#64748b' } },
    yAxis: { type: 'value', axisLine: { show: false }, splitLine: { lineStyle: { color: '#f1f5f9' } }, axisLabel: { color: '#64748b' } },
    series: [
      { name: '温度 °C', type: 'line', smooth: true, data: temps, itemStyle: { color: '#e11d48' }, areaStyle: { color: 'rgba(225, 29, 72, 0.1)' } },
      { name: '湿度 %', type: 'line', smooth: true, data: humis, itemStyle: { color: '#0284c7' }, areaStyle: { color: 'rgba(2, 132, 199, 0.1)' } },
    ],
  });
};

const initBarChart = () => {
  if (!todayChartRef.value) return;
  todayChart = echarts.init(todayChartRef.value);
  const bins = allBins.value;
  const names = bins.length ? bins.map(b => b.name) : ['A', 'B', 'C', 'D', 'E'];
  const weights = bins.map(() => {
    // 从 grainBatches 中无法直接关联到 bin，用 bin capacity 作为展示
    return 0;
  });
  // 如果有 grain batch 数据，按品种汇总
  const typeMap = new Map<string, number>();
  for (const gb of grainBatches.value) {
    typeMap.set(gb.grain_type, (typeMap.get(gb.grain_type) || 0) + gb.weight);
  }
  const typeNames = Array.from(typeMap.keys());
  const typeWeights = Array.from(typeMap.values());

  todayChart.setOption({
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: typeNames.length ? typeNames : names, axisLine: { lineStyle: { color: '#cbd5e1' } }, axisLabel: { color: '#64748b' } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f1f5f9' } }, axisLabel: { color: '#64748b' } },
    series: [{
      type: 'bar', barWidth: '40%',
      data: typeWeights.length ? typeWeights : weights,
      itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#7dd3fc' }, { offset: 1, color: '#0284c7' }]), borderRadius: [4, 4, 0, 0] },
    }],
  });
};

const initRadarChart = () => {
  if (!radarChartRef.value) return;
  radarChart = echarts.init(radarChartRef.value);
  // 按设备类型统计健康度
  const types = ['fan', 'cooling', 'fumigation'];
  const typeNames: Record<string, string> = { fan: '通风', cooling: '温控', fumigation: '熏蒸' };
  const values = types.map(t => {
    const ofType = devices.value.filter(d => d.type === t);
    if (!ofType.length) return 0;
    const onCount = ofType.filter(d => d.status === 'on' || d.status === 'active').length;
    return Math.round((onCount / ofType.length) * 100);
  });

  radarChart.setOption({
    radar: {
      indicator: types.map(t => ({ name: typeNames[t] || t, max: 100 })),
      axisName: { color: '#64748b' },
      splitArea: { areaStyle: { color: ['rgba(255,255,255,0.5)', 'rgba(248,250,252,0.5)'] } },
      splitLine: { lineStyle: { color: '#e2e8f0' } },
    },
    series: [{
      type: 'radar',
      data: [{ value: values, areaStyle: { color: 'rgba(125, 211, 252, 0.4)' }, itemStyle: { color: '#0ea5e9' } }],
    }],
  });
};

const initEnergyChart = () => {
  if (!energyChartRef.value) return;
  energyChart = echarts.init(energyChartRef.value);
  energyChart.setOption({
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: ['周一', '周二', '周三', '周四', '周五'], axisLine: { lineStyle: { color: '#cbd5e1' } }, axisLabel: { color: '#64748b' } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f1f5f9' } }, axisLabel: { color: '#64748b' } },
    series: [{
      type: 'line', smooth: true, data: [120, 132, 101, 134, 90],
      itemStyle: { color: '#38bdf8' },
      areaStyle: { color: 'rgba(56, 189, 248, 0.1)' },
    }],
  });
};

const initPieChart = () => {
  if (!pieChartRef.value) return;
  pieChart = echarts.init(pieChartRef.value);
  const typeMap = new Map<string, number>();
  for (const gb of grainBatches.value) {
    typeMap.set(gb.grain_type, (typeMap.get(gb.grain_type) || 0) + gb.weight);
  }
  const pieColors = ['#38bdf8', '#fbbf24', '#34d399', '#f472b6', '#a78bfa'];
  const pieData = Array.from(typeMap.entries()).map(([name, value], i) => ({
    value, name, itemStyle: { color: pieColors[i % pieColors.length] },
  }));
  if (!pieData.length) {
    pieData.push({ value: 1, name: '暂无数据', itemStyle: { color: '#cbd5e1' } });
  }
  pieChart.setOption({
    legend: { orient: 'vertical', right: '0%', top: 'center', textStyle: { color: '#64748b', fontSize: 10 } },
    series: [{
      type: 'pie', radius: ['50%', '80%'], center: ['40%', '50%'],
      data: pieData,
      label: { show: false },
    }],
  });
};

const refreshAIRiskChart = () => {
  if (!aiRiskChart) return;
  const bins = allBins.value;
  const names = bins.length ? bins.map(b => b.name) : ['无数据'];
  const moldData = bins.map(b => {
    const r = aiReports.value.find(rp => rp.binId === b.id);
    return r?.trendForecast.moldRiskIndex ?? 0;
  });
  const heatData = bins.map(b => {
    const r = aiReports.value.find(rp => rp.binId === b.id);
    return r?.trendForecast.heatRiskIndex ?? 0;
  });
  const pestData = bins.map(b => {
    const r = aiReports.value.find(rp => rp.binId === b.id);
    return r?.trendForecast.pestRiskIndex ?? 0;
  });
  aiRiskChart.setOption({
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(255,255,255,0.9)', textStyle: { color: '#334155' } },
    legend: { data: ['霉变风险', '发热风险', '虫害风险'], textStyle: { color: '#475569', fontSize: 10 }, top: 0 },
    grid: { left: '3%', right: '4%', bottom: '3%', top: '20%', containLabel: true },
    xAxis: { type: 'category', data: names, axisLabel: { color: '#64748b', fontSize: 9 }, axisLine: { lineStyle: { color: '#cbd5e1' } } },
    yAxis: { type: 'value', max: 100, axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: '#f1f5f9' } } },
    series: [
      { name: '霉变风险', type: 'bar', data: moldData, itemStyle: { color: '#e11d48' } },
      { name: '发热风险', type: 'bar', data: heatData, itemStyle: { color: '#f59e0b' } },
      { name: '虫害风险', type: 'bar', data: pestData, itemStyle: { color: '#8b5cf6' } },
    ],
  });
};

const initAIRiskChart = () => {
  if (!aiRiskChartRef.value) return;
  aiRiskChart = echarts.init(aiRiskChartRef.value);
  refreshAIRiskChart();
};

// ---- 工具函数 ----
const updateTime = () => {
  const now = new Date();
  currentTime.value = now.toLocaleString('zh-CN', { hour12: false });
};

const handleResize = () => {
  [trendChart, todayChart, radarChart, pieChart, energyChart, aiRiskChart].forEach(c => c?.resize());
};

// ---- 数据加载 ----
const loadData = async () => {
  try {
    const [metrics, whs, devs, batches, alerts, bins] = await Promise.all([
      fetchBinsLiveMetrics(),
      fetchWarehouses(),
      fetchDevices(),
      fetchGrainBatches(),
      fetchAlerts('active'),
      fetchAllBins(),
    ]);
    liveMetrics.value = metrics;
    warehouses.value = whs;
    devices.value = devs;
    grainBatches.value = batches;
    activeAlerts.value = alerts;
    allBins.value = bins;
    runPrediction();
    refreshAIRiskChart();
  } catch (e) {
    console.error('数据加载失败:', e);
  } finally {
    loading.value = false;
  }
};

// ---- 生命周期 ----
onMounted(async () => {
  updateTime();
  timer = setInterval(updateTime, 1000);
  await loadData();
  await nextTick();
  initTrendChart();
  initBarChart();
  initRadarChart();
  initEnergyChart();
  initPieChart();
  initAIRiskChart();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  clearInterval(timer);
  stopPolling();
  window.removeEventListener('resize', handleResize);
  [trendChart, todayChart, radarChart, pieChart, energyChart, aiRiskChart].forEach(c => c?.dispose());
});
</script>

<style scoped>
.data-panel {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 10;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

/* 加载状态 */
.loading-overlay {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 999;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  pointer-events: auto;
}

.loading-spinner {
  width: 36px;
  height: 36px;
  border: 3px solid rgba(14, 165, 233, 0.2);
  border-top-color: #0ea5e9;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  font-size: 14px;
  color: #475569;
  font-weight: 500;
}

/* 顶部标题 */
.header {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 800px;
  height: 100px;
  pointer-events: auto;
}

.header-content {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  height: 100%;
  padding: 40px 30px 0 0;
}

.time {
  font-size: 14px;
  color: #475569;
  font-weight: 500;
  letter-spacing: 1px;
}

/* 面板通用样式 */
.panel {
  position: absolute;
  top: 80px;
  width: 320px;
  bottom: 80px;
  pointer-events: auto;
}

.left-panel { left: 20px; }
.right-panel { right: 20px; }

.panel-inner {
  padding: 30px 20px;
  height: 100%;
  overflow-y: auto;
}

.panel-title {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 25px;
  padding-left: 12px;
  border-left: 4px solid #0ea5e9;
  text-shadow: 0 0 10px rgba(14, 165, 233, 0.2);
}

/* 数据卡片 */
.data-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 25px;
}

.data-card {
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.8);
  border-radius: 12px;
  padding: 15px 10px;
  text-align: center;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
}

.card-num {
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 4px;
}

.card-label {
  font-size: 12px;
  color: #64748b;
}

/* 仓储饱和度样式 */
.storage-levels {
  display: flex;
  flex-direction: column;
  gap: 12px;
  background: rgba(255, 255, 255, 0.4);
  padding: 15px;
  border-radius: 10px;
}

.storage-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.storage-label {
  font-size: 12px;
  color: #1e293b;
  font-weight: 600;
  width: 30px;
}

.unit { font-size: 10px; opacity: 0.8; margin-left: 2px; }

/* 图表容器 */
.chart-container { margin-bottom: 25px; }

.chart-title-box {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.chart-title {
  font-size: 14px;
  font-weight: 600;
  color: #334155;
}

.chart { width: 100%; height: 160px; }

/* 设备迷你卡片 */
.device-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 25px;
}

.device-mini-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  background: rgba(255, 255, 255, 0.4);
  border-radius: 8px;
}

.device-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.device-dot.running { background: #10b981; box-shadow: 0 0 8px #10b981; }
.device-dot.standby { background: #f59e0b; }

.device-name { font-size: 12px; color: #1e293b; font-weight: 500; }
.device-status-text { font-size: 10px; color: #64748b; }

/* 底部栏 */
.footer {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  width: 600px;
  pointer-events: auto;
}

.footer-glass {
  background: rgba(255, 255, 255, 0.5);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.8);
  border-radius: 50px;
  display: flex;
  justify-content: space-around;
  padding: 12px 30px;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}

.footer-item { text-align: center; }
.footer-label { font-size: 11px; color: #64748b; margin-bottom: 2px; display: block; }
.footer-value { font-size: 15px; font-weight: 700; color: #0ea5e9; }

/* AI 风险徽章 */
.ai-badge {
  font-size: 11px;
  padding: 2px 10px;
  border-radius: 10px;
  font-weight: 600;
  margin-left: auto;
}
.ai-badge.normal  { background: #dcfce7; color: #16a34a; }
.ai-badge.watch   { background: #fef3c7; color: #d97706; }
.ai-badge.warning { background: #ffedd5; color: #ea580c; }
.ai-badge.critical{ background: #fecaca; color: #dc2626; animation: pulse-badge 1s ease-in-out infinite; }

@keyframes pulse-badge {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

/* AI 预警汇总 */
.ai-alert-summary {
  display: flex;
  gap: 10px;
  margin-bottom: 25px;
}

.ai-alert-item {
  flex: 1;
  text-align: center;
  padding: 10px 5px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.8);
}

.ai-alert-count {
  display: block;
  font-size: 22px;
  font-weight: 700;
}

.ai-alert-label {
  font-size: 11px;
  color: #64748b;
}

.ai-alert-item.critical .ai-alert-count { color: #dc2626; }
.ai-alert-item.warning .ai-alert-count  { color: #ea580c; }
.ai-alert-item.watch .ai-alert-count    { color: #d97706; }

/* 滚动条 */
.panel-inner::-webkit-scrollbar { width: 4px; }
.panel-inner::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 10px; }
</style>
