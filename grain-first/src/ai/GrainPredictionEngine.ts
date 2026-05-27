/**
 * 智慧粮仓 AI 预测算法模块
 * 在数字孪生建模阶段嵌入，预留粮情霉变、粮食发热、虫害滋生三大预警推演端口
 * 建模完成后，直接依托 AI 开展粮情趋势仿真预判，实现建模+智能预判一体化
 */

// ============================================================
// 1. 基础类型定义
// ============================================================

/** 传感器实时数据快照 */
export interface SensorSnapshot {
  binId: number
  binName: string
  temperature: number   // °C
  humidity: number      // %
  co2Ppm: number        // ppm
  ph3Ppm: number        // ppm
  timestamp: number     // ms
}

/** 历史趋势数据点（用于AI推演） */
export interface TrendDataPoint {
  timestamp: number
  temperature: number
  humidity: number
  co2Ppm: number
  ph3Ppm: number
}

/** 预警等级 */
export enum AlertLevel {
  NORMAL    = 'normal',
  WATCH     = 'watch',     // 关注
  WARNING   = 'warning',   // 预警
  CRITICAL  = 'critical',  // 危急
}

/** 预警类型 */
export enum AlertType {
  MOLD   = 'mold',    // 粮情霉变
  HEAT   = 'heat',    // 粮食发热
  PEST   = 'pest',    // 虫害滋生
}

/** 单一预警结果 */
export interface AlertResult {
  type: AlertType
  level: AlertLevel
  title: string
  message: string
  currentValue: number
  thresholdValue: number
  trend: 'rising' | 'falling' | 'stable'
  predictedTimeToDanger: number | null  // 预计到达危险阈值的时间（小时），null表示未预测到
  suggestions: string[]
  triggeredAt: number
}

/** 仓位综合预测报告 */
export interface BinPredictionReport {
  binId: number
  binName: string
  evaluatedAt: number
  overallRisk: AlertLevel
  alerts: AlertResult[]
  trendForecast: TrendForecast
  aiConfidence: number  // 0-1
}

/** 趋势预测 */
export interface TrendForecast {
  temperature7d: number   // 7天后预测温度
  humidity7d: number      // 7天后预测湿度
  co2Ppm7d: number        // 7天后预测CO2
  moldRiskIndex: number   // 霉变风险指数 0-100
  heatRiskIndex: number   // 发热风险指数 0-100
  pestRiskIndex: number   // 虫害风险指数 0-100
}

// ============================================================
// 2. 阈值配置（粮情领域知识）
// ============================================================

/** 粮情霉变判断条件 */
const MOLD_RULES = {
  /** 湿度超过此值进入关注状态 */
  humidityWatch: 60,
  /** 湿度超过此值进入预警状态 */
  humidityWarning: 70,
  /** 湿度超过此值进入危急状态 */
  humidityCritical: 80,

  /** 温度配合湿度 — 温度在20-35°C区间霉菌活跃 */
  tempDangerLow: 20,
  tempDangerHigh: 35,

  /** CO2浓度异常升高说明微生物活动加剧 */
  co2Watch: 800,
  co2Warning: 1200,
  co2Critical: 2000,

  /** 湿度连续上升天数触发霉变推演 */
  humidityRisingDays: 3,
} as const;

/** 粮食发热判断条件 */
const HEAT_RULES = {
  /** 粮温超过此值为关注 */
  tempWatch: 25,
  /** 粮温超过此值为预警 */
  tempWarning: 30,
  /** 粮温超过此值为危急 */
  tempCritical: 35,

  /** 温度日升幅超过此值 (°C/天) 触发发热预警 */
  tempDailyRiseWarning: 2,
  tempDailyRiseCritical: 4,

  /** 连续升温天数触发发热推演 */
  tempRisingDays: 3,

  /** CO2升高伴随温度升高说明粮食呼吸作用加剧 */
  co2HeatThreshold: 1000,
} as const;

/** 虫害滋生判断条件 */
const PEST_RULES = {
  /** 温度在虫害适宜区间 */
  tempSuitableLow: 18,
  tempSuitableHigh: 32,

  /** 湿度在虫害适宜区间 */
  humiditySuitableLow: 50,
  humiditySuitableHigh: 75,

  /** CO2异常升高（虫害呼吸） */
  co2Watch: 600,
  co2Warning: 1000,

  /** PH3浓度低于阈值说明熏蒸效果下降，虫害风险上升 */
  ph3EffectiveMin: 200,
  ph3WarningMin: 100,

  /** 温湿度同时处于适宜区间连续天数 */
  suitableDays: 5,
} as const;

// ============================================================
// 3. AI 预测引擎核心
// ============================================================

export class GrainPredictionEngine {
  /** 历史趋势数据缓存，key=binId */
  private historyMap = new Map<number, TrendDataPoint[]>();
  /** 最大历史数据保留条数 */
  private maxHistoryLen = 168; // 一周按小时

  // ---- 数据输入端口 ----

  /** 录入传感器快照，触发一轮AI评估 */
  feed(snapshot: SensorSnapshot): BinPredictionReport {
    this.pushHistory(snapshot);
    const history = this.historyMap.get(snapshot.binId) || [];

    const alerts = [
      ...this.checkMold(snapshot, history),
      ...this.checkHeat(snapshot, history),
      ...this.checkPest(snapshot, history),
    ];

    const trendForecast = this.forecastTrend(history, snapshot);
    const overallRisk = this.assessOverall(alerts, trendForecast);

    return {
      binId: snapshot.binId,
      binName: snapshot.binName,
      evaluatedAt: Date.now(),
      overallRisk,
      alerts,
      trendForecast,
      aiConfidence: this.calcConfidence(alerts, history),
    };
  }

  /** 批量录入（多个仓位） */
  feedBatch(snapshots: SensorSnapshot[]): BinPredictionReport[] {
    return snapshots.map(s => this.feed(s));
  }

  // ---- 三大预警推演端口 ----

  /** 粮情霉变推演 */
  private checkMold(snap: SensorSnapshot, history: TrendDataPoint[]): AlertResult[] {
    const results: AlertResult[] = [];
    const { humidity, temperature, co2Ppm } = snap;

    // 湿度判断
    if (humidity >= MOLD_RULES.humidityCritical) {
      results.push(this.buildAlert(AlertType.MOLD, AlertLevel.CRITICAL, {
        title: '霉变危急预警',
        currentValue: humidity,
        thresholdValue: MOLD_RULES.humidityCritical,
        message: `仓内湿度 ${humidity}%，已严重超标，霉菌极易大量繁殖`,
      }, snap));
    } else if (humidity >= MOLD_RULES.humidityWarning) {
      const inDangerTemp = temperature >= MOLD_RULES.tempDangerLow && temperature <= MOLD_RULES.tempDangerHigh;
      const level = inDangerTemp ? AlertLevel.WARNING : AlertLevel.WATCH;
      results.push(this.buildAlert(AlertType.MOLD, level, {
        title: inDangerTemp ? '霉变风险预警' : '湿度偏高关注',
        currentValue: humidity,
        thresholdValue: MOLD_RULES.humidityWarning,
        message: inDangerTemp
          ? `湿度 ${humidity}% 且温度 ${temperature}°C 处于霉菌活跃区间，霉变风险较高`
          : `湿度 ${humidity}%，偏高，需关注`,
      }, snap));
    }

    // CO2异常 — 微生物代谢副产物
    if (co2Ppm >= MOLD_RULES.co2Critical) {
      results.push(this.buildAlert(AlertType.MOLD, AlertLevel.CRITICAL, {
        title: 'CO2浓度危急',
        currentValue: co2Ppm,
        thresholdValue: MOLD_RULES.co2Critical,
        message: `CO2浓度 ${co2Ppm}ppm，微生物活动剧烈，可能存在霉变`,
      }, snap));
    } else if (co2Ppm >= MOLD_RULES.co2Warning && humidity >= MOLD_RULES.humidityWatch) {
      results.push(this.buildAlert(AlertType.MOLD, AlertLevel.WARNING, {
        title: 'CO2浓度异常',
        currentValue: co2Ppm,
        thresholdValue: MOLD_RULES.co2Warning,
        message: `CO2 ${co2Ppm}ppm 伴随湿度 ${humidity}%，霉变风险上升`,
      }, snap));
    }

    // 湿度连续上升趋势推演
    if (history.length >= MOLD_RULES.humidityRisingDays * 24) {
      const recentHumidity = history.slice(-MOLD_RULES.humidityRisingDays * 24);
      const trend = this.calcTrend(recentHumidity.map(h => h.humidity));
      if (trend === 'rising') {
        const predicted = this.predictTimeToThreshold(
          recentHumidity.map(h => h.humidity),
          MOLD_RULES.humidityWarning,
        );
        if (predicted !== null && predicted <= 72) {
          results.push(this.buildAlert(AlertType.MOLD, AlertLevel.WATCH, {
            title: '湿度持续上升',
            currentValue: humidity,
            thresholdValue: MOLD_RULES.humidityWarning,
            message: `湿度连续上升，预计 ${predicted.toFixed(1)} 小时后达到预警线`,
          }, snap, predicted));
        }
      }
    }

    return results;
  }

  /** 粮食发热推演 */
  private checkHeat(snap: SensorSnapshot, history: TrendDataPoint[]): AlertResult[] {
    const results: AlertResult[] = [];
    const { temperature, co2Ppm } = snap;

    // 温度阈值判断
    if (temperature >= HEAT_RULES.tempCritical) {
      results.push(this.buildAlert(AlertType.HEAT, AlertLevel.CRITICAL, {
        title: '粮温危急预警',
        currentValue: temperature,
        thresholdValue: HEAT_RULES.tempCritical,
        message: `粮温 ${temperature}°C，已临界，可能发生自燃`,
      }, snap));
    } else if (temperature >= HEAT_RULES.tempWarning) {
      results.push(this.buildAlert(AlertType.HEAT, AlertLevel.WARNING, {
        title: '粮温异常偏高',
        currentValue: temperature,
        thresholdValue: HEAT_RULES.tempWarning,
        message: `粮温 ${temperature}°C，超出安全阈值，需及时通风降温`,
      }, snap));
    } else if (temperature >= HEAT_RULES.tempWatch) {
      results.push(this.buildAlert(AlertType.HEAT, AlertLevel.WATCH, {
        title: '粮温偏高关注',
        currentValue: temperature,
        thresholdValue: HEAT_RULES.tempWatch,
        message: `粮温 ${temperature}°C，持续监控中`,
      }, snap));
    }

    // 日温升幅判断
    if (history.length >= 24) {
      const yesterdayTemp = history[history.length - 24].temperature;
      const dailyRise = temperature - yesterdayTemp;
      if (dailyRise >= HEAT_RULES.tempDailyRiseCritical) {
        results.push(this.buildAlert(AlertType.HEAT, AlertLevel.CRITICAL, {
          title: '粮温急速攀升',
          currentValue: dailyRise,
          thresholdValue: HEAT_RULES.tempDailyRiseCritical,
          message: `24h升温 ${dailyRise.toFixed(1)}°C，速度异常，需立即处理`,
        }, snap));
      } else if (dailyRise >= HEAT_RULES.tempDailyRiseWarning) {
        results.push(this.buildAlert(AlertType.HEAT, AlertLevel.WARNING, {
          title: '粮温上升过快',
          currentValue: dailyRise,
          thresholdValue: HEAT_RULES.tempDailyRiseWarning,
          message: `24h升温 ${dailyRise.toFixed(1)}°C，需关注发热趋势`,
        }, snap));
      }
    }

    // CO2+温度 联合判断 — 粮食呼吸产热
    if (co2Ppm >= HEAT_RULES.co2HeatThreshold && temperature >= HEAT_RULES.tempWatch) {
      results.push(this.buildAlert(AlertType.HEAT, AlertLevel.WARNING, {
        title: '粮食呼吸异常',
        currentValue: co2Ppm,
        thresholdValue: HEAT_RULES.co2HeatThreshold,
        message: `CO2 ${co2Ppm}ppm + 温度 ${temperature}°C，粮食呼吸作用加剧，存在发热风险`,
      }, snap));
    }

    // 连续升温推演
    if (history.length >= HEAT_RULES.tempRisingDays * 24) {
      const recentTemps = history.slice(-HEAT_RULES.tempRisingDays * 24).map(h => h.temperature);
      const trend = this.calcTrend(recentTemps);
      if (trend === 'rising') {
        const predicted = this.predictTimeToThreshold(recentTemps, HEAT_RULES.tempWarning);
        if (predicted !== null && predicted <= 72) {
          results.push(this.buildAlert(AlertType.HEAT, AlertLevel.WATCH, {
            title: '温度持续攀升',
            currentValue: temperature,
            thresholdValue: HEAT_RULES.tempWarning,
            message: `温度 ${HEAT_RULES.tempRisingDays} 天内持续上升，预计 ${predicted.toFixed(1)} 小时后触发预警`,
          }, snap, predicted));
        }
      }
    }

    return results;
  }

  /** 虫害滋生推演 */
  private checkPest(snap: SensorSnapshot, history: TrendDataPoint[]): AlertResult[] {
    const results: AlertResult[] = [];
    const { temperature, humidity, co2Ppm, ph3Ppm } = snap;

    const tempSuitable =
      temperature >= PEST_RULES.tempSuitableLow && temperature <= PEST_RULES.tempSuitableHigh;
    const humiditySuitable =
      humidity >= PEST_RULES.humiditySuitableLow && humidity <= PEST_RULES.humiditySuitableHigh;

    // 温湿度适宜 + CO2异常 → 虫害迹象
    if (tempSuitable && humiditySuitable && co2Ppm >= PEST_RULES.co2Warning) {
      results.push(this.buildAlert(AlertType.PEST, AlertLevel.WARNING, {
        title: '虫害滋生预警',
        currentValue: co2Ppm,
        thresholdValue: PEST_RULES.co2Warning,
        message: `温湿度适宜虫害繁殖，CO2 ${co2Ppm}ppm 异常，虫害风险较高`,
      }, snap));
    } else if (tempSuitable && humiditySuitable && co2Ppm >= PEST_RULES.co2Watch) {
      results.push(this.buildAlert(AlertType.PEST, AlertLevel.WATCH, {
        title: '虫害滋生关注',
        currentValue: co2Ppm,
        thresholdValue: PEST_RULES.co2Watch,
        message: '温湿度处于虫害适宜区间，CO2偏高，需关注',
      }, snap));
    }

    // PH3熏蒸浓度不足 → 虫害防护减弱
    if (ph3Ppm > 0 && ph3Ppm < PEST_RULES.ph3WarningMin) {
      results.push(this.buildAlert(AlertType.PEST, AlertLevel.WARNING, {
        title: '熏蒸浓度不足',
        currentValue: ph3Ppm,
        thresholdValue: PEST_RULES.ph3EffectiveMin,
        message: `PH3浓度 ${ph3Ppm}ppm，低于有效防护浓度，虫害防护失效`,
      }, snap));
    } else if (ph3Ppm > 0 && ph3Ppm < PEST_RULES.ph3EffectiveMin) {
      results.push(this.buildAlert(AlertType.PEST, AlertLevel.WATCH, {
        title: '熏蒸浓度偏低',
        currentValue: ph3Ppm,
        thresholdValue: PEST_RULES.ph3EffectiveMin,
        message: `PH3 ${ph3Ppm}ppm，接近防护下限，建议补充熏蒸`,
      }, snap));
    }

    // 适宜天数推演
    if (history.length >= PEST_RULES.suitableDays * 24) {
      const recentSuitable = history
        .slice(-PEST_RULES.suitableDays * 24)
        .filter(h =>
          h.temperature >= PEST_RULES.tempSuitableLow &&
          h.temperature <= PEST_RULES.tempSuitableHigh &&
          h.humidity >= PEST_RULES.humiditySuitableLow &&
          h.humidity <= PEST_RULES.humiditySuitableHigh
        );
      const ratio = recentSuitable.length / (PEST_RULES.suitableDays * 24);
      if (ratio >= 0.8) {
        results.push(this.buildAlert(AlertType.PEST, AlertLevel.WARNING, {
          title: '虫害适宜环境持续',
          currentValue: Math.round(ratio * 100),
          thresholdValue: 80,
          message: `已连续 ${PEST_RULES.suitableDays} 天维持虫害适宜环境，虫害滋生概率极高`,
        }, snap));
      }
    }

    return results;
  }

  // ---- 趋势预测算法 ----

  /** 基于历史数据的趋势预测（简单线性回归+指数平滑） */
  private forecastTrend(history: TrendDataPoint[], snap: SensorSnapshot): TrendForecast {
    if (history.length < 24) {
      // 数据不足，用当前值做保守估计
      return {
        temperature7d: snap.temperature,
        humidity7d: snap.humidity,
        co2Ppm7d: snap.co2Ppm,
        moldRiskIndex: this.calcMoldRiskIndex(snap),
        heatRiskIndex: this.calcHeatRiskIndex(snap),
        pestRiskIndex: this.calcPestRiskIndex(snap),
      };
    }

    // 提取最近72小时数据做线性回归
    const recent = history.slice(-72);
    const temps = recent.map(h => h.temperature);
    const humids = recent.map(h => h.humidity);
    const co2s = recent.map(h => h.co2Ppm);

    const tempSlope = this.linearSlope(temps);
    const humidSlope = this.linearSlope(humids);
    const co2Slope = this.linearSlope(co2s);

    // 7天 = 168小时
    const hours7d = 168;
    const temp7d = snap.temperature + tempSlope * hours7d;
    const humid7d = snap.humidity + humidSlope * hours7d;
    const co27d = snap.co2Ppm + co2Slope * hours7d;

    // 模拟7天后的快照用于计算风险指数
    const forecastSnap: SensorSnapshot = {
      ...snap,
      temperature: Math.max(-10, Math.min(50, temp7d)),
      humidity: Math.max(0, Math.min(100, humid7d)),
      co2Ppm: Math.max(0, co27d),
    };

    return {
      temperature7d: +forecastSnap.temperature.toFixed(1),
      humidity7d: +forecastSnap.humidity.toFixed(1),
      co2Ppm7d: +forecastSnap.co2Ppm.toFixed(0),
      moldRiskIndex: this.calcMoldRiskIndex(forecastSnap),
      heatRiskIndex: this.calcHeatRiskIndex(forecastSnap),
      pestRiskIndex: this.calcPestRiskIndex(forecastSnap),
    };
  }

  // ---- 风险指数计算 ----

  private calcMoldRiskIndex(snap: SensorSnapshot): number {
    let score = 0;
    const { humidity, temperature, co2Ppm } = snap;

    // 湿度维度 (0-40分)
    if (humidity >= MOLD_RULES.humidityCritical) score += 40;
    else if (humidity >= MOLD_RULES.humidityWarning) score += 30;
    else if (humidity >= MOLD_RULES.humidityWatch) score += 15;

    // 温度适宜区间 (0-30分)
    if (temperature >= MOLD_RULES.tempDangerLow && temperature <= MOLD_RULES.tempDangerHigh) {
      score += 30;
    } else if (temperature >= MOLD_RULES.tempDangerLow - 5 && temperature <= MOLD_RULES.tempDangerHigh + 5) {
      score += 15;
    }

    // CO2维度 (0-30分)
    if (co2Ppm >= MOLD_RULES.co2Critical) score += 30;
    else if (co2Ppm >= MOLD_RULES.co2Warning) score += 20;
    else if (co2Ppm >= MOLD_RULES.co2Watch) score += 10;

    return Math.min(100, score);
  }

  private calcHeatRiskIndex(snap: SensorSnapshot): number {
    let score = 0;
    const { temperature, co2Ppm } = snap;

    if (temperature >= HEAT_RULES.tempCritical) score += 50;
    else if (temperature >= HEAT_RULES.tempWarning) score += 35;
    else if (temperature >= HEAT_RULES.tempWatch) score += 20;

    if (co2Ppm >= HEAT_RULES.co2HeatThreshold) score += 30;
    else if (co2Ppm >= HEAT_RULES.co2HeatThreshold * 0.7) score += 15;

    // 高温+高CO2叠加分
    if (temperature >= HEAT_RULES.tempWatch && co2Ppm >= HEAT_RULES.co2HeatThreshold) {
      score += 20;
    }

    return Math.min(100, score);
  }

  private calcPestRiskIndex(snap: SensorSnapshot): number {
    let score = 0;
    const { temperature, humidity, co2Ppm, ph3Ppm } = snap;

    const tempOk = temperature >= PEST_RULES.tempSuitableLow && temperature <= PEST_RULES.tempSuitableHigh;
    const humidOk = humidity >= PEST_RULES.humiditySuitableLow && humidity <= PEST_RULES.humiditySuitableHigh;

    if (tempOk && humidOk) {
      score += 35;
    } else if (tempOk || humidOk) {
      score += 15;
    }

    if (co2Ppm >= PEST_RULES.co2Warning) score += 35;
    else if (co2Ppm >= PEST_RULES.co2Watch) score += 20;

    if (ph3Ppm > 0 && ph3Ppm < PEST_RULES.ph3WarningMin) score += 30;
    else if (ph3Ppm > 0 && ph3Ppm < PEST_RULES.ph3EffectiveMin) score += 15;

    return Math.min(100, score);
  }

  // ---- 辅助算法 ----

  /** 计算数组的线性回归斜率 */
  private linearSlope(values: number[]): number {
    const n = values.length;
    if (n < 2) return 0;
    let sumX = 0, sumY = 0, sumXY = 0, sumX2 = 0;
    for (let i = 0; i < n; i++) {
      sumX += i;
      sumY += values[i];
      sumXY += i * values[i];
      sumX2 += i * i;
    }
    const denom = n * sumX2 - sumX * sumX;
    if (denom === 0) return 0;
    return (n * sumXY - sumX * sumY) / denom;
  }

  /** 判断趋势方向 */
  private calcTrend(values: number[]): 'rising' | 'falling' | 'stable' {
    const slope = this.linearSlope(values);
    if (slope > 0.01) return 'rising';
    if (slope < -0.01) return 'falling';
    return 'stable';
  }

  /** 预测达到目标阈值所需时间（小时） */
  private predictTimeToThreshold(values: number[], threshold: number): number | null {
    const slope = this.linearSlope(values);
    if (slope <= 0) return null; // 没有上升趋势
    const lastValue = values[values.length - 1];
    if (lastValue >= threshold) return 0;
    return (threshold - lastValue) / slope;
  }

  /** 综合风险评估 */
  private assessOverall(alerts: AlertResult[], forecast: TrendForecast): AlertLevel {
    const maxRiskIndex = Math.max(
      forecast.moldRiskIndex,
      forecast.heatRiskIndex,
      forecast.pestRiskIndex,
    );
    if (alerts.some(a => a.level === AlertLevel.CRITICAL) || maxRiskIndex >= 80) {
      return AlertLevel.CRITICAL;
    }
    if (alerts.some(a => a.level === AlertLevel.WARNING) || maxRiskIndex >= 60) {
      return AlertLevel.WARNING;
    }
    if (alerts.some(a => a.level === AlertLevel.WATCH) || maxRiskIndex >= 30) {
      return AlertLevel.WATCH;
    }
    return AlertLevel.NORMAL;
  }

  /** AI置信度计算 */
  private calcConfidence(alerts: AlertResult[], history: TrendDataPoint[]): number {
    // 历史数据越多，置信度越高
    const dataFactor = Math.min(1, history.length / 72); // 72数据点饱和
    // 预警越多，置信度越高（因为有明确异常信号）
    const alertFactor = alerts.length > 0 ? 0.9 : 0.6;
    return +(dataFactor * 0.6 + alertFactor * 0.4).toFixed(2);
  }

  /** 构建预警结果 */
  private buildAlert(
    type: AlertType,
    level: AlertLevel,
    info: {
      title: string
      currentValue: number
      thresholdValue: number
      message: string
    },
    snap: SensorSnapshot,
    predictedHours?: number,
  ): AlertResult {
    return {
      type,
      level,
      title: `[${snap.binName}] ${info.title}`,
      message: info.message,
      currentValue: info.currentValue,
      thresholdValue: info.thresholdValue,
      trend: this.calcTrend(
        (this.historyMap.get(snap.binId) || []).slice(-24).map(h => {
          switch (type) {
            case AlertType.MOLD: return h.humidity;
            case AlertType.HEAT: return h.temperature;
            case AlertType.PEST: return h.co2Ppm;
          }
        }),
      ),
      predictedTimeToDanger: predictedHours ?? null,
      suggestions: this.getSuggestions(type, level),
      triggeredAt: Date.now(),
    };
  }

  /** 根据预警类型和等级生成处理建议 */
  private getSuggestions(type: AlertType, level: AlertLevel): string[] {
    const mold: Record<string, string[]> = {
      [AlertLevel.WATCH]:   ['加强通风降低湿度', '增加巡检频次'],
      [AlertLevel.WARNING]: ['立即启动除湿设备', '检查仓房密封性', '取样检测霉菌指标'],
      [AlertLevel.CRITICAL]:['启动应急预案', '倒仓翻晒', '通知粮库负责人', '联系专业熏蒸团队'],
      [AlertLevel.NORMAL]:  [],
    };
    const heat: Record<string, string[]> = {
      [AlertLevel.WATCH]:   ['加强粮温监控频率', '检查通风系统运行状态'],
      [AlertLevel.WARNING]: ['启动强制通风降温', '排查局部发热点', '考虑倒仓散热'],
      [AlertLevel.CRITICAL]:['立即启动应急降温', '组织翻仓作业', '通知消防部门', '全员警戒'],
      [AlertLevel.NORMAL]:  [],
    };
    const pest: Record<string, string[]> = {
      [AlertLevel.WATCH]:   ['增加虫害检测频次', '检查熏蒸设备状态'],
      [AlertLevel.WARNING]: ['启动熏蒸作业', '设置诱捕器监测虫口密度', '取样鉴别虫种'],
      [AlertLevel.CRITICAL]:['全面熏蒸处理', '隔离受感染仓位', '联系植保专家', '评估粮食损失'],
      [AlertLevel.NORMAL]:  [],
    };
    const map = type === AlertType.MOLD ? mold : type === AlertType.HEAT ? heat : pest;
    return map[level] || [];
  }

  // ---- 历史数据管理 ----

  private pushHistory(snap: SensorSnapshot): void {
    let history = this.historyMap.get(snap.binId);
    if (!history) {
      history = [];
      this.historyMap.set(snap.binId, history);
    }
    history.push({
      timestamp: snap.timestamp,
      temperature: snap.temperature,
      humidity: snap.humidity,
      co2Ppm: snap.co2Ppm,
      ph3Ppm: snap.ph3Ppm,
    });
    // 保留最近N条
    if (history.length > this.maxHistoryLen) {
      history.splice(0, history.length - this.maxHistoryLen);
    }
  }

  /** 获取仓位历史数据（供外部查询） */
  getHistory(binId: number): TrendDataPoint[] {
    return this.historyMap.get(binId) || [];
  }

  /** 清除指定仓位历史数据 */
  clearHistory(binId: number): void {
    this.historyMap.delete(binId);
  }

  /** 重置引擎 */
  reset(): void {
    this.historyMap.clear();
  }
}

// ============================================================
// 4. 单例导出（全局共享一个引擎实例）
// ============================================================

export const grainPredictionEngine = new GrainPredictionEngine();

// ============================================================
// 5. Vue Composable — 便捷集成到组件
// ============================================================

import { ref, computed, onUnmounted } from 'vue';

export function useGrainPrediction() {
  const reports = ref<BinPredictionReport[]>([]);
  const engine = grainPredictionEngine;
  let pollTimer: ReturnType<typeof setInterval> | null = null;

  /** 提交传感器数据并获取预测报告 */
  function evaluate(snapshots: SensorSnapshot[]) {
    reports.value = snapshots.map(s => engine.feed(s));
  }

  /** 评估单仓位 */
  function evaluateSingle(snapshot: SensorSnapshot): BinPredictionReport {
    const report = engine.feed(snapshot);
    // 更新reports中对应仓位
    const idx = reports.value.findIndex(r => r.binId === snapshot.binId);
    if (idx >= 0) reports.value[idx] = report;
    else reports.value.push(report);
    return report;
  }

  /** 高危预警数量 */
  const criticalCount = computed(() =>
    reports.value.filter(r => r.overallRisk === AlertLevel.CRITICAL).length,
  );

  /** 预警数量 */
  const warningCount = computed(() =>
    reports.value.filter(r => r.overallRisk === AlertLevel.WARNING).length,
  );

  /** 关注数量 */
  const watchCount = computed(() =>
    reports.value.filter(r => r.overallRisk === AlertLevel.WATCH).length,
  );

  /** 停止定时轮询 */
  function stopPolling() {
    if (pollTimer) {
      clearInterval(pollTimer);
      pollTimer = null;
    }
  }

  onUnmounted(() => stopPolling());

  return {
    engine,
    reports,
    evaluate,
    evaluateSingle,
    criticalCount,
    warningCount,
    watchCount,
    stopPolling,
    AlertLevel,
    AlertType,
  };
}
