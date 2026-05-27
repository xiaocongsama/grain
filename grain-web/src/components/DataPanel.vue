<template>
  <div class="data-panel">
    <div class="bg-grid"></div>

    <div class="header">
      <div class="header-content">
        <span class="header-title">智慧粮仓数字孪生监控平台</span>
        <div class="time-box">
          <span class="time-icon">◷</span>
          <span class="time">{{ currentTime }}</span>
        </div>
      </div>
    </div>

    <div class="header-icons">
      <span class="header-icon" title="分类">📁</span>
      <span class="header-icon" title="通知">🔔</span>
      <span class="header-icon" title="账户">👤</span>
      <span class="header-icon" title="大屏">🖥</span>
    </div>

    <div class="panel left-panel">
      <dv-border-box-13 :color="['#dbe6f7', '#dbe6f7']" backgroundColor="rgba(253, 254, 254, 0.6)">
        <div class="panel-inner">
          <div class="panel-title">
            <span class="title-icon">◈</span> 实时监测数据
            <div class="title-line"></div>
          </div>

          <div class="data-cards">
            <div class="data-card">
              <div class="card-glow"></div>
              <div class="card-label">总储量</div>
              <div class="card-num" style="color: #2ea6fe;">5500 <span class="unit">吨</span></div>
            </div>

            <div class="data-card">
              <div class="card-glow"></div>
              <div class="card-label">平均温度</div>
              <div class="card-num" style="color: #fb7185;">22.3 <span class="unit">°C</span></div>
            </div>

            <div class="data-card">
              <div class="card-glow"></div>
              <div class="card-label">平均湿度</div>
              <div class="card-num" style="color: #38bdf8;">56.5 <span class="unit">%</span></div>
            </div>

            <div class="data-card">
              <div class="card-glow"></div>
              <div class="card-label">CO2浓度</div>
              <div class="card-num" style="color: #2dd4bf;">0.04 <span class="unit">%</span></div>
            </div>

            <div class="data-card">
              <div class="card-glow"></div>
              <div class="card-label">O2浓度</div>
              <div class="card-num" style="color: #0ea5e9;">20.9 <span class="unit">%</span></div>
            </div>

            <div class="data-card warning-card">
              <div class="warning-pulse"></div>
              <div class="card-label" style="color: #fda4af;">实时预警</div>
              <div class="card-num" style="color: #f43f5e;">{{ warningCount }} <span class="unit">条</span></div>
            </div>
          </div>

          <div class="chart-container">
            <div class="chart-title-box">
              <span class="tech-rect"></span>
              <span class="chart-title">仓储饱和度</span>
            </div>
            <div class="storage-levels">
              <div class="storage-item">
                <span class="storage-label">A区</span>
                <dv-percent-pond :config="storageConfigA" style="width:200px;height:12px;" />
              </div>
              <div class="storage-item">
                <span class="storage-label">B区</span>
                <dv-percent-pond :config="storageConfigB" style="width:200px;height:12px;" />
              </div>
            </div>
          </div>

          <div class="chart-container">
            <div class="chart-title-box">
              <span class="tech-rect"></span>
              <span class="chart-title">温湿度趋势</span>
            </div>
            <div ref="trendChartRef" class="chart"></div>
          </div>

          <div class="chart-container">
            <div class="chart-title-box">
              <span class="tech-rect"></span>
              <span class="chart-title">分仓储量统计</span>
            </div>
            <div ref="todayChartRef" class="chart"></div>
          </div>
        </div>
      </dv-border-box-13>
    </div>

    <div class="panel right-panel">
      <dv-border-box-13 :color="['#dbe6f7', '#dbe6f7']" backgroundColor="rgba(253, 254, 254, 0.6)">
        <div class="panel-inner">
          <div class="panel-title">
            <span class="title-icon">◈</span> 系统运行分析
            <div class="title-line"></div>
          </div>

          <div class="chart-container">
            <div class="chart-title-box">
              <span class="tech-rect"></span>
              <span class="chart-title">能耗统计 <span class="title-unit">(kWh)</span></span>
            </div>
            <div ref="energyChartRef" class="chart"></div>
          </div>

          <div class="chart-container">
            <div class="chart-title-box">
              <span class="tech-rect"></span>
              <span class="chart-title">设备健康度</span>
            </div>
            <div ref="radarChartRef" class="chart"></div>
          </div>

          <div class="device-grid">
            <div v-for="device in devices" :key="device.name" class="device-mini-card">
              <div class="device-icon-box" :class="device.statusClass">
                <div class="device-dot"></div>
              </div>
              <div class="device-info">
                <div class="device-name">{{ device.name }}</div>
                <div class="device-status-text" :class="device.statusClass">{{ device.status }}</div>
              </div>
            </div>
          </div>

          <div class="chart-container">
            <div class="chart-title-box">
              <span class="tech-rect"></span>
              <span class="chart-title">储粮品种分布</span>
            </div>
            <div ref="pieChartRef" class="chart"></div>
          </div>
        </div>
      </dv-border-box-13>
    </div>

    <div class="footer">
      <div class="footer-glass">
        <div class="footer-glow"></div>
        <div v-for="(item, index) in footerData" :key="index" class="footer-item">
          <div class="footer-label">{{ item.label }}</div>
          <div class="footer-value">{{ item.value }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// ... [保留您原有的所有 JS/TS 逻辑，完全无需修改] ...
import { ref, reactive, onMounted, onUnmounted, nextTick } from 'vue';
import * as echarts from 'echarts';
import type { EChartsOption, ECharts } from 'echarts';

const currentTime = ref('');
const warningCount = ref(2);
let timer: number;

const storageConfigA = reactive({ value: 78, lineDash: [10, 2], colors: ['#0ea5e9', '#38bdf8'], textColor: '#f8fafc' });
const storageConfigB = reactive({ value: 45, lineDash: [10, 2], colors: ['#0ea5e9', '#38bdf8'], textColor: '#f8fafc' });

const trendChartRef = ref<HTMLElement | null>(null);
const todayChartRef = ref<HTMLElement | null>(null);
const radarChartRef = ref<HTMLElement | null>(null);
const pieChartRef = ref<HTMLElement | null>(null);
const energyChartRef = ref<HTMLElement | null>(null);

let trendChart: ECharts | null = null;
let todayChart: ECharts | null = null;
let radarChart: ECharts | null = null;
let pieChart: ECharts | null = null;
let energyChart: ECharts | null = null;

const devices = ref([
  { name: '通风系统', status: '正常运行', statusClass: 'running' },
  { name: '温控系统', status: '自动调节', statusClass: 'running' },
  { name: '安防系统', status: '实时监控', statusClass: 'running' },
  { name: '输送系统', status: '待机中', statusClass: 'standby' }
]);

const footerData = [
  { label: '在线终端', value: '128' },
  { label: '今日入库', value: '856t' },
  { label: '今日出库', value: '623t' },
  { label: '系统状态', value: '稳定' }
];

const initTrendChart = () => {
  if (!trendChartRef.value) return;
  trendChart = echarts.init(trendChartRef.value);
  trendChart.setOption({
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.9)', borderColor: '#38bdf8', textStyle: { color: '#f8fafc' } },
    legend: { data: ['温度', '湿度'], textStyle: { color: '#94a3b8' }, top: 0, icon: 'circle', itemWidth: 8 },
    grid: { left: '3%', right: '4%', bottom: '0%', top: '15%', containLabel: true },
    xAxis: { type: 'category', data: ['06:00', '12:00', '18:00', '00:00'], axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8', fontFamily: 'DIN Alternate, monospace' } },
    yAxis: { type: 'value', axisLine: { show: false }, splitLine: { lineStyle: { color: 'rgba(51, 65, 85, 0.3)', type: 'dashed' } }, axisLabel: { color: '#94a3b8' } },
    series: [
      { name: '温度', type: 'line', smooth: true, showSymbol: false, data: [20, 25, 22, 19], itemStyle: { color: '#fb7185' }, areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(251, 113, 133, 0.3)' }, { offset: 1, color: 'rgba(251, 113, 133, 0)' }]) } },
      { name: '湿度', type: 'line', smooth: true, showSymbol: false, data: [60, 55, 59, 62], itemStyle: { color: '#38bdf8' }, areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(56, 189, 248, 0.3)' }, { offset: 1, color: 'rgba(56, 189, 248, 0)' }]) } }
    ]
  });
};

const initTodayChart = () => {
  if (!todayChartRef.value) return;
  todayChart = echarts.init(todayChartRef.value);
  todayChart.setOption({
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.9)', borderColor: '#38bdf8', textStyle: { color: '#f8fafc' } },
    grid: { left: '3%', right: '4%', bottom: '0%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: ['A区', 'B区', 'C区', 'D区', 'E区'], axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8' } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: 'rgba(51, 65, 85, 0.3)', type: 'dashed' } }, axisLabel: { color: '#94a3b8', fontFamily: 'DIN Alternate, monospace' } },
    series: [{
      type: 'bar', barWidth: '30%', data: [1200, 800, 1500, 900, 1100],
      itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#38bdf8' }, { offset: 1, color: 'rgba(14, 165, 233, 0.1)' }]), borderRadius: [4, 4, 0, 0] }
    }]
  });
};

const initRadarChart = () => {
  if (!radarChartRef.value) return;
  radarChart = echarts.init(radarChartRef.value);
  radarChart.setOption({
    radar: {
      indicator: [{ name: '通风', max: 100 }, { name: '温控', max: 100 }, { name: '消防', max: 100 }, { name: '安防', max: 100 }, { name: '输送', max: 100 }],
      radius: '65%',
      axisName: { color: '#666e80' },
      splitArea: { areaStyle: { color: ['rgba(30, 41, 59, 0.2)', 'rgba(15, 23, 42, 0.4)'] } },
      splitLine: { lineStyle: { color: 'rgba(56, 189, 248, 0.2)' } },
      axisLine: { lineStyle: { color: 'rgba(56, 189, 248, 0.2)' } }
    },
    series: [{ type: 'radar', data: [{ value: [95, 90, 85, 92, 78], symbol: 'circle', symbolSize: 4, itemStyle: { color: '#38bdf8' }, areaStyle: { color: 'rgba(56, 189, 248, 0.3)' }, lineStyle: { color: '#38bdf8', width: 1 } }] }]
  });
};

const initEnergyChart = () => {
  if (!energyChartRef.value) return;
  energyChart = echarts.init(energyChartRef.value);
  energyChart.setOption({
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(15,23,42,0.9)', borderColor: '#38bdf8', textStyle: { color: '#f8fafc' } },
    grid: { left: '3%', right: '4%', bottom: '0%', top: '10%', containLabel: true },
    xAxis: { type: 'category', data: ['周一', '周二', '周三', '周四', '周五'], axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8' } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: 'rgba(51, 65, 85, 0.3)', type: 'dashed' } }, axisLabel: { color: '#94a3b8', fontFamily: 'DIN Alternate, monospace' } },
    series: [{
      type: 'line', smooth: true, showSymbol: false, data: [120, 132, 101, 134, 90],
      itemStyle: { color: '#2dd4bf' },
      areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(45, 212, 191, 0.3)' }, { offset: 1, color: 'rgba(45, 212, 191, 0)' }]) }
    }]
  });
};

const initPieChart = () => {
  if (!pieChartRef.value) return;
  pieChart = echarts.init(pieChartRef.value);
  pieChart.setOption({
    tooltip: { trigger: 'item', backgroundColor: 'rgba(15,23,42,0.9)', borderColor: '#38bdf8', textStyle: { color: '#f8fafc' } },
    legend: { orient: 'vertical', right: '5%', top: 'center', textStyle: { color: '#666e80', fontSize: 12 }, icon: 'circle', itemWidth: 8 },
    series: [{
      type: 'pie', radius: ['55%', '75%'], center: ['35%', '50%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 4 },
      data: [{ value: 2500, name: '小麦', itemStyle: { color: '#0ea5e9' } }, { value: 1800, name: '稻谷', itemStyle: { color: '#38bdf8' } }, { value: 1200, name: '饲料', itemStyle: { color: '#2dd4bf' } }],
      label: { show: false }
    }]
  });
};

const updateTime = () => {
  const now = new Date();
  currentTime.value = now.toLocaleString('zh-CN', { hour12: false }).replace(/\//g, '-');
};

const handleResize = () => {
  [trendChart, todayChart, radarChart, pieChart, energyChart].forEach(c => c?.resize());
};

onMounted(async () => {
  updateTime();
  timer = setInterval(updateTime, 1000);
  await nextTick();
  initTrendChart(); initTodayChart(); initRadarChart(); initPieChart(); initEnergyChart();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  clearInterval(timer);
  window.removeEventListener('resize', handleResize);
  [trendChart, todayChart, radarChart, pieChart, energyChart].forEach(c => c?.dispose());
});
</script>

<style scoped>
/* 全局字体与变量 */
.data-panel {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 10;
  font-family: 'DIN Alternate', 'Helvetica Neue', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  color: #242940;
  overflow: hidden;
}

/* 科技感背景网格 */
.bg-grid {
  position: absolute;
  width: 100%;
  height: 100%;
  background-image:
    linear-gradient(rgba(56, 189, 248, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(56, 189, 248, 0.03) 1px, transparent 1px);
  background-size: 40px 40px;
  z-index: -1;
  pointer-events: none;
}

/* 顶部标题栏 */
.header {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 1600px;
  height: 80px;
  pointer-events: auto;
  background: url('/border/title.png') no-repeat center center;
  background-size: contain;
}

.header-content {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  padding: 89px 40px 0 40px;
}

.header-title {
  position: absolute;
  top: 36%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 25px;
  font-weight: 700;
  color: #1f2b46;
  letter-spacing: 4px;
  white-space: nowrap;
}

.header-icons {
  position: absolute;
  top: 31px;
  right: 60px;
  display: flex;
  gap: 16px;
  pointer-events: auto;
  z-index: 11;
}

.header-icon {
  font-size: 20px;
  cursor: pointer;
  transition: transform 0.2s;
}

.header-icon:hover {
  transform: scale(1.2);
}

.time-box {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(250, 252, 254, 0.5);
  border: 1px solid rgba(56, 189, 248, 0.3);
  padding: 4px 12px;
  border-radius: 20px;
  box-shadow: 0 0 15px rgba(56, 189, 248, 0.1) inset;
}

.time-icon {
  color: #38bdf8;
  font-size: 16px;
}

.time {
  font-size: 14px;
  color: #666e80;
  font-weight: 500;
  letter-spacing: 1px;
}

/* 面板通用布局 */
.panel {
  position: absolute;
  top: 85px;
  width: 360px;
  /* 稍微加宽，避免内容拥挤 */
  bottom: 80px;
  pointer-events: auto;
  backdrop-filter: blur(8px);
  /* 玻璃毛玻璃效果 */
}

.left-panel {
  left: 20px;
}

.right-panel {
  right: 20px;
}

.panel-inner {
  padding: 25px 20px;
  height: 100%;
  overflow-y: auto;
  box-sizing: border-box;
}

/* 模块主标题 - 赛博朋克风 */
.panel-title {
  display: flex;
  align-items: center;
  font-size: 18px;
  font-weight: 600;
  color: #1f2b46;
  margin-bottom: 20px;
  position: relative;
}

.title-icon {
  color: #38bdf8;
  margin-right: 8px;
  font-size: 16px;
  animation: rotate-icon 4s linear infinite;
}

@keyframes rotate-icon {
  0% {
    transform: rotate(0deg);
  }

  100% {
    transform: rotate(360deg);
  }
}

.title-line {
  flex: 1;
  height: 1px;
  margin-left: 15px;
  background: linear-gradient(90deg, rgba(56, 189, 248, 0.5) 0%, transparent 100%);
}

/* 顶部数据卡片 - 彻底重构 */
.data-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 30px;
}

.data-card {
  position: relative;
  background: #fdfefe;
  border: 1px solid rgba(56, 189, 248, 0.15);
  border-radius: 4px;
  padding: 12px 15px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: center;
  transition: all 0.3s ease;
}

.data-card:hover {
  border-color: rgba(56, 189, 248, 0.6);
  box-shadow: inset 0 0 20px rgba(56, 189, 248, 0.1), 0 0 10px rgba(56, 189, 248, 0.2);
  transform: translateY(-2px);
}

.card-glow {
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: #38bdf8;
  box-shadow: 0 0 10px #38bdf8;
}

.card-label {
  font-size: 12px;
  color: #94a3b8;
  margin-bottom: 4px;
}

.card-num {
  font-size: 22px;
  font-weight: 700;
}

.unit {
  font-size: 12px;
  opacity: 0.6;
  font-weight: normal;
}

/* 预警卡片特效 */
.warning-card {
  border-color: rgba(244, 63, 94, 0.3);
  background: #fdfefe;
}

.warning-pulse {
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: #f43f5e;
  box-shadow: 0 0 10px #f43f5e;
  animation: pulse-border 1.5s infinite;
}

@keyframes pulse-border {
  0% {
    opacity: 1;
  }

  50% {
    opacity: 0.3;
  }

  100% {
    opacity: 1;
  }
}

/* 图表容器通用样式 */
.chart-container {
  margin-bottom: 25px;
}

.chart-title-box {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  background: linear-gradient(90deg, rgba(56, 189, 248, 0.1) 0%, transparent 100%);
  padding: 4px 10px;
  border-radius: 2px;
}

.tech-rect {
  width: 4px;
  height: 12px;
  background: #0ea5e9;
  box-shadow: 0 0 8px #0ea5e9;
}

.chart-title {
  font-size: 14px;
  font-weight: 500;
  color: #242940;
}

.title-unit {
  font-size: 12px;
  color: #64748b;
  margin-left: 4px;
}

.chart {
  width: 100%;
  height: 170px;
}

/* 统一高度，避免拥挤 */

/* 仓储饱和度条修改 */
.storage-levels {
  display: flex;
  flex-direction: column;
  gap: 15px;
  padding: 10px 5px;
}

.storage-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.storage-label {
  font-size: 13px;
  color: #666e80;
  font-weight: 500;
  width: 40px;
}

/* 设备状态网格 - 优化排版 */
.device-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 25px;
}

.device-mini-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.4);
  border: 1px solid rgba(148, 163, 184, 0.1);
  border-radius: 4px;
  transition: background 0.3s;
}

.device-mini-card:hover {
  background: rgba(30, 41, 59, 0.8);
}

.device-icon-box {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(15, 23, 42, 0.8);
}

.device-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.running .device-dot {
  background: #10b981;
  box-shadow: 0 0 10px #10b981;
}

.running.device-icon-box {
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.device-status-text.running {
  color: #10b981;
}

.standby .device-dot {
  background: #f59e0b;
  box-shadow: 0 0 10px #f59e0b;
}

.standby.device-icon-box {
  border: 1px solid rgba(245, 158, 11, 0.3);
}

.device-status-text.standby {
  color: #f59e0b;
}

.device-info {
  flex: 1;
}

.device-name {
  font-size: 13px;
  color: #242940;
  margin-bottom: 2px;
}

.device-status-text {
  font-size: 11px;
}

/* 底部发光信息栏 */
.footer {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  width: 700px;
  pointer-events: auto;
}

.footer-glass {
  position: relative;
  background: rgba(255, 255, 255, 1);
  backdrop-filter: blur(12px);
  border-top: 1px solid rgba(56, 189, 248, 0.3);
  border-bottom: 1px solid rgba(56, 189, 248, 0.1);
  display: flex;
  justify-content: space-around;
  padding: 15px 30px;
  clip-path: polygon(5% 0, 95% 0, 100% 100%, 0 100%);
  /* 梯形切角设计 */
}

.footer-glow {
  position: absolute;
  top: 0;
  left: 10%;
  right: 10%;
  height: 1px;
  background: linear-gradient(90deg, transparent, #38bdf8, transparent);
  box-shadow: 0 0 15px #38bdf8;
}

.footer-item {
  text-align: center;
}

.footer-label {
  font-size: 12px;
  color: #94a3b8;
  margin-bottom: 4px;
  text-transform: uppercase;
}

.footer-value {
  font-size: 18px;
  font-weight: 700;
  color: #3BA0F9;
}

/* 隐藏或美化滚动条 */
.panel-inner::-webkit-scrollbar {
  width: 2px;
}

.panel-inner::-webkit-scrollbar-thumb {
  background: rgba(56, 189, 248, 0.3);
  border-radius: 2px;
}

.panel-inner::-webkit-scrollbar-track {
  background: transparent;
}
</style>