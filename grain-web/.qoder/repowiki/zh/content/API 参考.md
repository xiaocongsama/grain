# API 参考

<cite>
**本文引用的文件**
- [src/components/ThreeScene.vue](file://src/components/ThreeScene.vue)
- [src/components/DataPanel.vue](file://src/components/DataPanel.vue)
- [src/App.vue](file://src/App.vue)
- [src/main.ts](file://src/main.ts)
- [package.json](file://package.json)
- [tsconfig.json](file://tsconfig.json)
- [node_modules/@types/three/src/Three.d.ts](file://node_modules/@types/three/src/Three.d.ts)
- [node_modules/@kjgl77/datav-vue3/dist/components/BorderBox11/src/BorderBox11.d.ts](file://node_modules/@kjgl77/datav-vue3/dist/components/BorderBox11/src/BorderBox11.d.ts)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件为 Grain 数字孪生项目的 API 参考文档，覆盖 ThreeScene 三维场景组件与 DataPanel 数据面板组件的公共接口、数据绑定、事件监听、状态查询、组件间通信机制、ECharts 图表集成 API、Three.js 扩展接口与自定义方法，以及 TypeScript 类型定义与接口规范。文档同时提供调用流程图与类图，帮助开发者快速理解与使用。

## 项目结构
Grain 采用 Vue 3 + Vite + TypeScript 构建，主应用由 ThreeScene 与 DataPanel 两个核心组件构成，通过 App.vue 组合展示。

```mermaid
graph TB
App["App.vue<br/>组合 ThreeScene 与 DataPanel"] --> ThreeScene["ThreeScene.vue<br/>三维场景"]
App --> DataPanel["DataPanel.vue<br/>数据面板与图表"]
main_ts["main.ts<br/>注册 DataV 插件"] --> App
pkg["package.json<br/>依赖声明"] --> main_ts
pkg --> ThreeScene
pkg --> DataPanel
ts_cfg["tsconfig.json<br/>编译配置"] --> main_ts
```

**图表来源**
- [src/App.vue:1-27](file://src/App.vue#L1-L27)
- [src/main.ts:1-6](file://src/main.ts#L1-L6)
- [package.json:1-26](file://package.json#L1-L26)
- [tsconfig.json:1-23](file://tsconfig.json#L1-L23)

**章节来源**
- [src/App.vue:1-27](file://src/App.vue#L1-L27)
- [src/main.ts:1-6](file://src/main.ts#L1-L6)
- [package.json:1-26](file://package.json#L1-L26)
- [tsconfig.json:1-23](file://tsconfig.json#L1-L23)

## 核心组件
- ThreeScene：基于 Three.js 的三维场景渲染器，负责模型加载、交互、动画与 UI 控件。
- DataPanel：基于 ECharts 的数据可视化面板，包含多个图表与设备状态展示。

**章节来源**
- [src/components/ThreeScene.vue:1-793](file://src/components/ThreeScene.vue#L1-L793)
- [src/components/DataPanel.vue:1-489](file://src/components/DataPanel.vue#L1-L489)

## 架构总览
ThreeScene 与 DataPanel 在 App.vue 中并列渲染，DataPanel 通过 DataV 组件库实现边框与装饰元素；ThreeScene 通过 Three.js 实现场景构建与交互；两者之间无直接耦合，通过外部状态或事件进行松耦合通信。

```mermaid
graph TB
subgraph "应用层"
App["App.vue"]
end
subgraph "视图层"
TS["ThreeScene.vue"]
DP["DataPanel.vue"]
end
subgraph "第三方库"
THREE["three"]
DATAV["@kjgl77/datav-vue3"]
ECharts["echarts"]
GSAP["gsap"]
end
App --> TS
App --> DP
DP --> DATAV
DP --> ECharts
TS --> THREE
TS --> GSAP
```

**图表来源**
- [src/App.vue:1-27](file://src/App.vue#L1-L27)
- [src/main.ts:1-6](file://src/main.ts#L1-L6)
- [src/components/ThreeScene.vue:30-36](file://src/components/ThreeScene.vue#L30-L36)
- [src/components/DataPanel.vue:148-151](file://src/components/DataPanel.vue#L148-L151)

## 详细组件分析

### ThreeScene 组件 API 规范
- 组件职责
  - 初始化场景、相机、渲染器与控制器
  - 加载 GLTF 模型并组织为公共环境、外观与内部三组
  - 提供全景视角切换与内外部模式切换
  - 支持鼠标点击交互与弹窗信息展示
  - 管理加载进度与遮罩层
  - 响应窗口尺寸变化并重绘

- 公共接口与行为
  - 方法
    - initScene(): void
      - 初始化场景、灯光、地面、水体、装饰物、粒子系统与模型加载
      - 参数：无
      - 返回：无
      - 复杂度：初始化阶段 O(N)（N 为加载资源数），渲染循环 O(1)
    - handlePanorama(): void
      - 使用 GSAP 缓动动画将相机与目标点回到初始位置
      - 参数：无
      - 返回：无
    - handleToggleInternal(): void
      - 在外部外观组与内部组之间切换可见性
      - 参数：无
      - 返回：无
    - focusOnModel(object: THREE.Object3D): void
      - 根据模型尺寸与类型计算相机位置并缓动聚焦
      - 参数：object - 交互对象
      - 返回：无
    - showPopup(object: THREE.Object3D): void
      - 基于 Canvas 渲染动态弹窗材质并挂载到场景
      - 参数：object - 交互对象
      - 返回：无
    - hidePopup(): void
      - 移除弹窗并释放纹理与材质资源
      - 参数：无
      - 返回：无
    - animate(): void
      - 请求下一帧动画，更新控制器与粒子系统，执行渲染
      - 参数：无
      - 返回：无
    - handleResize(): void
      - 更新相机宽高比与渲染尺寸
      - 参数：无
      - 返回：无
    - onMouseClick(event: MouseEvent): void
      - 射线拾取交互，触发聚焦与弹窗
      - 参数：event - 鼠标事件
      - 返回：无
  - 状态与属性
    - isLoading: boolean
      - 是否处于加载中
    - loadingProgress: number
      - 加载进度百分比
    - isInternal: boolean
      - 当前是否处于内部模式
    - container: HTMLElement | null
      - 容器引用
    - scene/camera/renderer/controls/particlesMesh
      - Three.js 核心对象引用
    - interactiveModels: THREE.Object3D[]
      - 可交互模型集合
  - 事件与生命周期
    - onMounted: 调用 initScene 并绑定 resize 与 click 事件
    - onUnmounted: 取消动画、移除事件、释放渲染器与资源
  - 数据绑定
    - 通过响应式 ref 管理加载状态与模式切换
  - 事件监听
    - 窗口 resize 事件
    - 容器点击事件
  - 状态查询
    - 获取当前 isInternal、isLoading、loadingProgress 等

- 交互流程（点击聚焦与弹窗）
```mermaid
sequenceDiagram
participant U as "用户"
participant C as "容器"
participant TS as "ThreeScene"
participant R as "Raycaster"
participant S as "Scene"
participant P as "Popup"
U->>C : "点击"
C->>TS : "onMouseClick(event)"
TS->>R : "setFromCamera(mouse, camera)"
TS->>S : "intersectObjects(interactiveModels)"
alt "命中交互对象"
TS->>TS : "focusOnModel(object)"
TS->>P : "showPopup(object)"
else "未命中"
TS->>P : "hidePopup()"
end
```

**图表来源**
- [src/components/ThreeScene.vue:546-639](file://src/components/ThreeScene.vue#L546-L639)

- 类关系（简化）
```mermaid
classDiagram
class ThreeScene {
+initScene() void
+handlePanorama() void
+handleToggleInternal() void
+focusOnModel(object) void
+showPopup(object) void
+hidePopup() void
+animate() void
+handleResize() void
+onMouseClick(event) void
+isLoading boolean
+loadingProgress number
+isInternal boolean
+container HTMLElement
}
class Scene
class Camera
class WebGLRenderer
class OrbitControls
class Raycaster
class Points
class Object3D
ThreeScene --> Scene : "持有"
ThreeScene --> Camera : "持有"
ThreeScene --> WebGLRenderer : "持有"
ThreeScene --> OrbitControls : "持有"
ThreeScene --> Raycaster : "使用"
ThreeScene --> Points : "粒子系统"
ThreeScene --> Object3D : "交互模型"
```

**图表来源**
- [src/components/ThreeScene.vue:30-688](file://src/components/ThreeScene.vue#L30-L688)
- [node_modules/@types/three/src/Three.d.ts:1-200](file://node_modules/@types/three/src/Three.d.ts#L1-L200)

- 使用示例（路径）
  - 切换内外模式：[src/components/ThreeScene.vue:539-544](file://src/components/ThreeScene.vue#L539-L544)
  - 全景视角：[src/components/ThreeScene.vue:521-537](file://src/components/ThreeScene.vue#L521-L537)
  - 点击交互与弹窗：[src/components/ThreeScene.vue:546-639](file://src/components/ThreeScene.vue#L546-L639)

**章节来源**
- [src/components/ThreeScene.vue:30-688](file://src/components/ThreeScene.vue#L30-L688)
- [node_modules/@types/three/src/Three.d.ts:1-200](file://node_modules/@types/three/src/Three.d.ts#L1-L200)

### DataPanel 组件 API 规范
- 组件职责
  - 实时时间显示与定时刷新
  - 储位饱和度、温湿度趋势、今日分仓储量统计、能耗统计、设备健康雷达图、储粮品种分布等图表
  - 设备状态列表展示
  - 底部信息栏展示

- 公共接口与行为
  - 方法
    - initTrendChart(): void
      - 初始化温湿度趋势折线图
      - 参数：无
      - 返回：无
    - initTodayChart(): void
      - 初始化今日分仓储量柱状图
      - 参数：无
      - 返回：无
    - initRadarChart(): void
      - 初始化设备健康雷达图
      - 参数：无
      - 返回：无
    - initEnergyChart(): void
      - 初始化能耗折线图
      - 参数：无
      - 返回：无
    - initPieChart(): void
      - 初始化储粮品种分布饼图
      - 参数：无
      - 返回：无
    - updateTime(): void
      - 更新当前时间字符串
      - 参数：无
      - 返回：无
    - handleResize(): void
      - 调用各图表实例 resize
      - 参数：无
      - 返回：无
  - 状态与属性
    - currentTime: string
    - warningCount: number
    - storageConfigA/storageConfigB: reactive 对象（用于 PercentPond）
    - trendChartRef/todayChartRef/radarChartRef/pieChartRef/energyChartRef: HTMLElement 引用
    - trendChart/todayChart/radarChart/pieChart/energyChart: ECharts 实例
    - devices: 设备状态数组
    - footerData: 底部信息数组
  - 事件与生命周期
    - onMounted: 初始化时间定时器与图表，绑定 resize 事件
    - onUnmounted: 清理定时器与图表实例
  - 数据绑定
    - 使用 ref 与 reactive 管理图表配置与状态
  - 事件监听
    - 窗口 resize 事件
  - 状态查询
    - 获取当前时间、预警数量、设备状态、底部信息

- 图表配置与集成
  - ECharts 初始化与 setOption 调用
  - 图表类型：折线图、柱状图、雷达图、饼图
  - DataV 组件：BorderBox11、BorderBox13、PercentPond、Decoration-3/6 等

- 使用示例（路径）
  - 初始化图表：[src/components/DataPanel.vue:198-268](file://src/components/DataPanel.vue#L198-L268)
  - 时间更新与定时器：[src/components/DataPanel.vue:270-277](file://src/components/DataPanel.vue#L270-L277)
  - 设备状态与底部信息：[src/components/DataPanel.vue:184-196](file://src/components/DataPanel.vue#L184-L196)

- 类关系（简化）
```mermaid
classDiagram
class DataPanel {
+initTrendChart() void
+initTodayChart() void
+initRadarChart() void
+initEnergyChart() void
+initPieChart() void
+updateTime() void
+handleResize() void
+currentTime string
+warningCount number
+storageConfigA reactive
+storageConfigB reactive
+devices array
+footerData array
}
class ECharts
class EChartsOption
DataPanel --> ECharts : "持有实例"
DataPanel --> EChartsOption : "配置"
```

**图表来源**
- [src/components/DataPanel.vue:148-292](file://src/components/DataPanel.vue#L148-L292)

**章节来源**
- [src/components/DataPanel.vue:148-292](file://src/components/DataPanel.vue#L148-L292)

### 组件间通信与事件传递机制
- 当前实现
  - ThreeScene 与 DataPanel 在 App.vue 中并列渲染，无直接的 props 或 emits 通信
  - 交互方式主要通过 ThreeScene 的点击与弹窗，DataPanel 通过定时器与图表实例管理自身状态
- 建议的通信方案（概念性）
  - 使用全局状态管理（如 Pinia）或事件总线（如 mitt）在组件间传递数据
  - 通过 DataPanel 的图表实例与 ThreeScene 的模型数据联动（例如点击某模型时同步 DataPanel 的选中项）

```mermaid
sequenceDiagram
participant App as "App.vue"
participant TS as "ThreeScene.vue"
participant DP as "DataPanel.vue"
App->>TS : "渲染"
App->>DP : "渲染"
Note over TS,DP : "当前无直接通信，可通过全局状态或事件总线实现联动"
```

**图表来源**
- [src/App.vue:1-27](file://src/App.vue#L1-L27)

**章节来源**
- [src/App.vue:1-27](file://src/App.vue#L1-L27)

### ECharts 图表组件集成 API 与配置选项
- 集成方式
  - 通过 ref 获取 DOM 容器，调用 echarts.init 创建实例，随后 setOption 配置图表
- 常用配置要点
  - tooltip、legend、grid、xAxis/yAxis、series（type、smooth、data、itemStyle、areaStyle 等）
  - 雷达图 radar 指示器与系列配置
  - 饼图 radius、center、label 隐藏等
- 生命周期
  - onMounted 初始化图表，onUnmounted dispose 实例

**章节来源**
- [src/components/DataPanel.vue:198-268](file://src/components/DataPanel.vue#L198-L268)
- [src/components/DataPanel.vue:279-291](file://src/components/DataPanel.vue#L279-L291)

### Three.js 相关扩展接口与自定义方法
- 扩展与封装
  - 模型加载：GLTFLoader、LoadingManager、userData 注入（id/name/info/sizeY）
  - 场景构建：辅助方法创建工业油罐、集装箱堆栈、路灯、道路、绿化带、粒子系统
  - 交互：Raycaster 射线拾取、OrbitControls 控制器、GSAP 缓动
  - 资源管理：纹理贴图加载与重复、阴影、雾气、相机与渲染器配置
- 自定义方法
  - createIndustrialTank/createContainerStack/createStreetLight/createRoad 等
  - createBoxPlaceholder、createInternalPlaceholders
  - roundRect（Canvas 绘制弹窗背景）

**章节来源**
- [src/components/ThreeScene.vue:80-518](file://src/components/ThreeScene.vue#L80-L518)
- [src/components/ThreeScene.vue:520-674](file://src/components/ThreeScene.vue#L520-L674)

### TypeScript 类型定义与接口规范
- 依赖类型
  - @types/three：导出 Three 核心类型（Object3D、Scene、Camera、WebGLRenderer、Raycaster、Points 等）
  - @kjgl77/datav-vue3：导出 DataV 组件类型（如 BorderBox11Props）
- 项目类型配置
  - tsconfig.json 启用严格模式、模块解析、ESNext 目标与路径别名
- 推荐实践
  - 明确 ref 与 reactive 的类型约束
  - 为 ECharts 实例与 Three.js 对象添加明确类型注解
  - 为 props 与 emits 使用 ExtractPropTypes 生成类型

**章节来源**
- [node_modules/@types/three/src/Three.d.ts:1-200](file://node_modules/@types/three/src/Three.d.ts#L1-L200)
- [node_modules/@kjgl77/datav-vue3/dist/components/BorderBox11/src/BorderBox11.d.ts:1-53](file://node_modules/@kjgl77/datav-vue3/dist/components/BorderBox11/src/BorderBox11.d.ts#L1-L53)
- [tsconfig.json:1-23](file://tsconfig.json#L1-L23)

## 依赖关系分析
- 外部依赖
  - three：三维场景核心
  - @kjgl77/datav-vue3：数据面板边框与装饰组件
  - echarts：图表可视化
  - gsap：缓动动画
  - vue：框架基础
- 内部依赖
  - ThreeScene 依赖 three 与 gsap
  - DataPanel 依赖 @kjgl77/datav-vue3 与 echarts
  - main.ts 注册 DataV 插件并挂载应用

```mermaid
graph LR
main_ts["main.ts"] --> datav["@kjgl77/datav-vue3"]
main_ts --> app["App.vue"]
app --> ts["ThreeScene.vue"]
app --> dp["DataPanel.vue"]
ts --> three["three"]
ts --> gsap["gsap"]
dp --> datav
dp --> echarts["echarts"]
```

**图表来源**
- [src/main.ts:1-6](file://src/main.ts#L1-L6)
- [src/App.vue:1-27](file://src/App.vue#L1-L27)
- [package.json:11-24](file://package.json#L11-L24)

**章节来源**
- [package.json:11-24](file://package.json#L11-L24)
- [src/main.ts:1-6](file://src/main.ts#L1-L6)

## 性能考量
- 渲染性能
  - 合理设置阴影贴图尺寸与类型，避免过高的分辨率导致性能下降
  - 控制粒子数量与渲染频率，必要时降低采样率
  - 使用 requestAnimationFrame 与控制器 damping 减少抖动与功耗
- 资源加载
  - 使用 LoadingManager 监听加载进度，合理拆分模型与纹理资源
  - 纹理重复与 wrap 设置需平衡视觉质量与内存占用
- 交互与动画
  - GSAP 缓动仅在需要时启用，避免频繁创建动画实例
  - 图表 resize 仅在窗口变化时触发，减少不必要的重绘

[本节为通用指导，无需特定文件来源]

## 故障排查指南
- 模型加载失败
  - 检查模型路径与服务器访问权限
  - 确认 GLTFLoader 与 LoadingManager 配置正确
- 点击无响应
  - 确认容器已绑定 click 事件且 isInternal 未阻止交互
  - 检查射线拾取与 interactiveModels 是否正确填充
- 图表不显示或空白
  - 确认容器 ref 已挂载且 setOption 配置正确
  - 检查 onUnmounted 是否正确 dispose 实例
- 性能卡顿
  - 降低阴影贴图分辨率或关闭软阴影
  - 减少粒子数量或降低动画频率

**章节来源**
- [src/components/ThreeScene.vue:446-456](file://src/components/ThreeScene.vue#L446-L456)
- [src/components/ThreeScene.vue:546-568](file://src/components/ThreeScene.vue#L546-L568)
- [src/components/DataPanel.vue:279-291](file://src/components/DataPanel.vue#L279-L291)

## 结论
本文档系统梳理了 ThreeScene 与 DataPanel 的公共接口、数据绑定、事件监听、状态查询、组件间通信机制、ECharts 图表集成与 Three.js 扩展方法，并提供了 TypeScript 类型参考与调用流程图。建议在实际开发中结合全局状态或事件总线实现组件联动，持续关注渲染与资源加载性能，确保数字孪生系统的流畅体验。

[本节为总结，无需特定文件来源]

## 附录
- 关键实现路径索引
  - ThreeScene 初始化与交互：[src/components/ThreeScene.vue:169-518](file://src/components/ThreeScene.vue#L169-L518)
  - ThreeScene 动画与资源管理：[src/components/ThreeScene.vue:656-687](file://src/components/ThreeScene.vue#L656-L687)
  - DataPanel 图表初始化：[src/components/DataPanel.vue:198-268](file://src/components/DataPanel.vue#L198-L268)
  - DataPanel 生命周期与事件：[src/components/DataPanel.vue:279-291](file://src/components/DataPanel.vue#L279-L291)
  - 应用入口与插件注册：[src/main.ts:1-6](file://src/main.ts#L1-L6)
  - 依赖与类型配置：[package.json:11-24](file://package.json#L11-L24)，[tsconfig.json:1-23](file://tsconfig.json#L1-L23)

[本节为索引，无需特定文件来源]