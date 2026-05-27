# 三维场景组件 ThreeScene.vue

<cite>
**本文引用的文件**
- [ThreeScene.vue](file://src/components/ThreeScene.vue)
- [main.ts](file://src/main.ts)
- [App.vue](file://src/App.vue)
- [DataPanel.vue](file://src/components/DataPanel.vue)
- [package.json](file://package.json)
- [index.html](file://index.html)
- [style.css](file://src/style.css)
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
本文件为 ThreeScene.vue 三维场景组件的全面技术文档，面向希望理解与扩展该数字孪生场景的开发者。内容涵盖：
- 三维场景初始化流程与渲染器配置
- 相机控制系统与交互事件处理
- 几何体创建与管理、光照系统、材质与纹理应用
- 用户交互（鼠标点击、键盘控制、触摸手势）与模型选择
- 模型加载与缓存策略、动画循环与渲染优化
- 场景切换（外部/内部视角）、全景视角与模型聚焦
- 性能优化建议与常见问题解决方案

## 项目结构
该工程采用 Vue 3 + Vite 的前端架构，ThreeScene.vue 作为主场景组件，配合 DataPanel.vue 提供数据面板，整体通过 App.vue 组合展示。

```mermaid
graph TB
A["index.html<br/>入口页面"] --> B["src/main.ts<br/>应用入口"]
B --> C["src/App.vue<br/>根组件"]
C --> D["src/components/ThreeScene.vue<br/>三维场景组件"]
C --> E["src/components/DataPanel.vue<br/>数据面板组件"]
D --> F["public/model/*.glb<br/>模型资源"]
D --> G["public/texture/Metal041A/*.jpg<br/>材质贴图"]
```

图表来源
- [index.html:1-26](file://index.html#L1-L26)
- [main.ts:1-6](file://src/main.ts#L1-L6)
- [App.vue:1-27](file://src/App.vue#L1-L27)
- [ThreeScene.vue:1-793](file://src/components/ThreeScene.vue#L1-L793)
- [DataPanel.vue:1-489](file://src/components/DataPanel.vue#L1-L489)

章节来源
- [index.html:1-26](file://index.html#L1-L26)
- [main.ts:1-6](file://src/main.ts#L1-L6)
- [App.vue:1-27](file://src/App.vue#L1-L27)
- [package.json:1-26](file://package.json#L1-L26)

## 核心组件
- ThreeScene.vue：负责场景初始化、渲染循环、交互事件、模型加载与切换、UI 控件等。
- DataPanel.vue：与 ThreeScene 并列展示，提供数据可视化与系统状态信息。
- main.ts/App.vue：应用启动与根组件挂载。

章节来源
- [ThreeScene.vue:1-793](file://src/components/ThreeScene.vue#L1-L793)
- [DataPanel.vue:1-489](file://src/components/DataPanel.vue#L1-L489)
- [main.ts:1-6](file://src/main.ts#L1-L6)
- [App.vue:1-27](file://src/App.vue#L1-L27)

## 架构总览
ThreeScene.vue 采用模块化设计，将场景分为“公共环境组”、“外部粮仓组”、“内部粮仓组”，并通过分组实现外部/内部视角切换；通过 OrbitControls 提供相机控制；通过 GLTFLoader 加载模型；通过 CanvasTexture 动态生成弹窗提示；通过 GSAP 实现平滑的相机移动与聚焦。

```mermaid
graph TB
subgraph "场景与渲染"
S["Scene<br/>场景容器"]
C["PerspectiveCamera<br/>透视相机"]
R["WebGLRenderer<br/>渲染器"]
O["OrbitControls<br/>轨道控制器"]
end
subgraph "光源系统"
AL["AmbientLight<br/>环境光"]
DL["DirectionalLight<br/>太阳光"]
end
subgraph "几何与材质"
G["Ground Plane<br/>地面"]
W["Water Plane<br/>水面"]
P["Particles Points<br/>粒子云"]
BZ["Green Zones<br/>绿化带"]
RD["Roads<br/>道路"]
CM["CommonModels Group<br/>公共环境组"]
EG["External Silos Group<br/>外部粮仓组"]
IG["Internal Silos Group<br/>内部粮仓组"]
end
subgraph "交互与UI"
RC["Raycaster<br/>射线拾取"]
M["Mouse Vector2<br/>鼠标坐标"]
POP["Popup Sprite<br/>弹窗提示"]
BTN["UI Buttons<br/>全景/内部切换"]
end
subgraph "模型加载"
LM["LoadingManager<br/>加载进度"]
LDR["GLTFLoader<br/>模型加载器"]
end
S --> G
S --> W
S --> P
S --> BZ
S --> RD
S --> CM
S --> EG
S --> IG
S --> AL
S --> DL
S --> C
C --> O
O --> R
R --> S
M --> RC
RC --> S
RC --> POP
LDR --> LM
LDR --> EG
LDR --> CM
```

图表来源
- [ThreeScene.vue:169-518](file://src/components/ThreeScene.vue#L169-L518)
- [ThreeScene.vue:546-639](file://src/components/ThreeScene.vue#L546-L639)
- [ThreeScene.vue:656-674](file://src/components/ThreeScene.vue#L656-L674)

## 详细组件分析

### 初始化流程与场景构建
- 场景与背景：创建 Scene，设置浅蓝背景与远雾，便于表现远距离与空间层次。
- 相机与渲染器：根据容器尺寸初始化 PerspectiveCamera，设置近远裁剪面；初始化 WebGLRenderer，启用抗锯齿与透明背景，开启阴影与 PCFSoft 阴影贴图，输出颜色空间为 sRGB。
- 控制器：启用阻尼与极角限制，设置最小/最大距离，提升操控体验。
- 光源：环境光与方向光，方向光开启阴影并配置阴影相机视锥与分辨率。
- 地面与水面：使用双贴图（漫反射、粗糙度、金属度、法线）的 MeshStandardMaterial，地面双面显示，水面半透明。
- 装饰元素：科技风透明装饰板、草坪/绿化带、道路与虚线、集装箱堆栈、工业油罐、路灯等，均加入公共环境组。
- 粒子系统：BufferGeometry + PointsMaterial 创建微尘粒子，实现写实风格的漂浮与发光效果。
- 占位符与内部场景：为每个粮仓位置创建半透明占位方块，作为内部场景的视觉提示。
- 模型加载：使用 LoadingManager 监听加载进度，GLTFLoader 异步加载多个模型，按配置设置旋转、缩放、定位与 userData，分别加入公共或外部组，并收集可交互对象。

章节来源
- [ThreeScene.vue:169-518](file://src/components/ThreeScene.vue#L169-L518)

### 相机控制系统与交互事件
- 相机控制：OrbitControls 提供平移、缩放、旋转，阻尼参数使相机运动更自然。
- 鼠标交互：计算归一化屏幕坐标，使用 Raycaster 与可交互对象集合进行拾取，命中后生成 CanvasTexture 的 Sprite 弹窗并聚焦目标。
- 键盘与触摸：代码中未显式绑定键盘事件与触摸手势，当前交互主要依赖 OrbitControls 与鼠标点击。

章节来源
- [ThreeScene.vue:203-210](file://src/components/ThreeScene.vue#L203-L210)
- [ThreeScene.vue:546-599](file://src/components/ThreeScene.vue#L546-L599)

### 几何体创建与管理
- 地面与水面：PlaneGeometry + StandardMaterial，水面透明与高金属度增强反射。
- 装饰块与绿化：随机大小的透明装饰板与低多边形灌木，营造科技感与生态氛围。
- 道路：道路主体与中心虚线，支持旋转对齐方向。
- 集装箱堆栈：多层堆叠，随机颜色，投射与接收阴影。
- 工业油罐：圆柱体主体+锥形顶+底座支撑，投射阴影。
- 路灯：灯杆、灯头、光源球体，投射阴影。
- 占位符：为每个粮仓创建半透明方块，内部场景时可见。

章节来源
- [ThreeScene.vue:80-160](file://src/components/ThreeScene.vue#L80-L160)
- [ThreeScene.vue:226-330](file://src/components/ThreeScene.vue#L226-L330)
- [ThreeScene.vue:355-411](file://src/components/ThreeScene.vue#L355-L411)
- [ThreeScene.vue:431-444](file://src/components/ThreeScene.vue#L431-L444)

### 光照系统与材质纹理
- 光源：环境光提供基础照明，方向光模拟太阳光，开启阴影并配置阴影贴图尺寸与相机视锥。
- 地面材质：使用四张贴图（漫反射、粗糙度、金属度、法线），重复铺贴，双面显示，投射与接收阴影。
- 水面材质：半透明、高金属度，增强水面反射与折射效果。
- 其他材质：标准材质配合粗糙度与金属度，部分对象设置透明度与自发光以突出内部场景。

章节来源
- [ThreeScene.vue:211-225](file://src/components/ThreeScene.vue#L211-L225)
- [ThreeScene.vue:226-256](file://src/components/ThreeScene.vue#L226-L256)
- [ThreeScene.vue:265-277](file://src/components/ThreeScene.vue#L265-L277)
- [ThreeScene.vue:331-342](file://src/components/ThreeScene.vue#L331-L342)
- [ThreeScene.vue:431-444](file://src/components/ThreeScene.vue#L431-L444)

### 模型加载与缓存策略
- 加载管理：LoadingManager 监听 onProgress/onLoad，驱动加载遮罩层进度与完成状态。
- 模型加载：GLTFLoader 异步加载 .glb 模型，统一设置缩放、旋转、定位与 userData，遍历子对象设置阴影与粗糙度。
- 分组策略：公共模型（如办公楼、厂房、sector 区域）加入公共组；外部粮仓模型加入外部组；内部场景通过占位符组实现。
- 缓存策略：Three.js 默认缓存已加载纹理与几何体；可通过手动 dispose 释放不再使用的纹理与材质，避免内存泄漏。

章节来源
- [ThreeScene.vue:446-497](file://src/components/ThreeScene.vue#L446-L497)
- [ThreeScene.vue:499-516](file://src/components/ThreeScene.vue#L499-L516)

### 动画循环与渲染优化
- 动画循环：requestAnimationFrame 调用 animate，更新控制器、旋转与漂浮动画，最后执行 render。
- 渲染优化：启用抗锯齿、PCFSoft 阴影、sRGB 输出；合理设置相机近远裁剪面与视野；仅在需要时更新弹窗与粒子动画。
- 性能建议：减少不必要的几何体数量与复杂度；合并静态几何体；使用实例化渲染（如大量重复对象）；降低阴影贴图分辨率或关闭非关键阴影。

章节来源
- [ThreeScene.vue:656-667](file://src/components/ThreeScene.vue#L656-L667)

### 场景切换与模型选择
- 外部/内部视角切换：通过 isInternal 状态切换 externalSiloGroup 与 internalSiloGroup 的可见性。
- 全景视角：使用 GSAP 平滑过渡到初始相机位置与目标点。
- 模型选择：鼠标点击触发 Raycaster 拾取，命中后生成弹窗并聚焦目标；支持不同模型的聚焦偏移（如 sector 模型从相反方向聚焦）。

章节来源
- [ThreeScene.vue:520-544](file://src/components/ThreeScene.vue#L520-L544)
- [ThreeScene.vue:521-537](file://src/components/ThreeScene.vue#L521-L537)
- [ThreeScene.vue:546-599](file://src/components/ThreeScene.vue#L546-L599)
- [ThreeScene.vue:601-639](file://src/components/ThreeScene.vue#L601-L639)

### UI 控件与弹窗提示
- UI 控件：全景按钮与内部/外观切换按钮，使用 DataV 组件库样式。
- 弹窗提示：Canvas 绘制文本与边框，生成 CanvasTexture，创建 Sprite 并定位在目标模型上方，支持隐藏与资源释放。

章节来源
- [ThreeScene.vue:17-27](file://src/components/ThreeScene.vue#L17-L27)
- [ThreeScene.vue:601-639](file://src/components/ThreeScene.vue#L601-L639)

## 依赖关系分析
- 运行时依赖：Vue 3、Three.js、GSAP、@kjgl77/datav-vue3。
- 开发依赖：TypeScript、Vite、vue-tsc。
- 资源依赖：模型文件（.glb）与材质贴图（.jpg）位于 public 目录。

```mermaid
graph LR
P["package.json<br/>依赖声明"] --> V["Vue 3"]
P --> T["Three.js"]
P --> G["GSAP"]
P --> D["DataV"]
P --> TS["TypeScript"]
P --> VT["Vite"]
P --> VTS["vue-tsc"]
TS --> V
VT --> V
VTS --> V
T --> |"渲染与3D"| ThreeScene["ThreeScene.vue"]
G --> |"动画过渡"| ThreeScene
D --> |"UI组件"| ThreeScene
ThreeScene --> |"模型/纹理"| Public["public/model & public/texture"]
```

图表来源
- [package.json:11-24](file://package.json#L11-L24)
- [ThreeScene.vue:32-35](file://src/components/ThreeScene.vue#L32-L35)

章节来源
- [package.json:1-26](file://package.json#L1-L26)

## 性能考量
- 渲染器与着色：启用抗锯齿与 sRGB 输出，阴影贴图为 PCFSoft，平衡质量与性能。
- 几何体与材质：大量使用 BufferGeometry 与标准材质，减少 CPU 开销；水面与装饰物采用透明与半透明，注意排序与混合。
- 动画与更新：仅在必要时更新弹窗与粒子，避免每帧昂贵操作。
- 资源管理：及时释放不再使用的纹理与材质，避免内存泄漏。
- 建议：在低端设备上可降低阴影贴图分辨率、禁用非关键阴影、减少粒子数量、合并静态几何体、使用 LOD 或简化模型。

## 故障排查指南
- 模型加载失败
  - 检查模型路径是否正确，确认 public/model 下存在对应 .glb 文件。
  - 查看浏览器网络面板与控制台错误。
  - 确认 GLTFLoader 与 LoadingManager 正常工作。
- 纹理未生效
  - 确认 public/texture/Metal041A 下存在对应贴图文件。
  - 检查 wrap 与 repeat 设置是否正确。
- 相机控制异常
  - 检查容器尺寸变化与 resize 事件处理。
  - 确认 OrbitControls 的阻尼与距离限制参数合理。
- 弹窗不显示
  - 检查鼠标拾取逻辑与可交互对象集合。
  - 确认 CanvasTexture 创建与 Sprite 添加成功。
- 性能问题
  - 关注帧率与 GPU 使用率，适当降低阴影质量或粒子数量。
  - 合并静态几何体，减少 draw call。

章节来源
- [ThreeScene.vue:446-497](file://src/components/ThreeScene.vue#L446-L497)
- [ThreeScene.vue:656-674](file://src/components/ThreeScene.vue#L656-L674)

## 结论
ThreeScene.vue 通过清晰的模块化设计与合理的 Three.js 配置，实现了高质量的数字孪生场景：包含完整的场景构建、光照与材质、模型加载与交互、动画与渲染优化，并提供了便捷的场景切换与弹窗提示。开发者可在现有基础上进一步扩展模型缓存、LOD、触摸手势与键盘快捷键，以满足更复杂的业务需求。

## 附录

### 交互序列图：模型点击与弹窗
```mermaid
sequenceDiagram
participant U as "用户"
participant C as "ThreeScene.vue"
participant RC as "Raycaster"
participant S as "Scene"
participant P as "Popup Sprite"
U->>C : "鼠标点击"
C->>RC : "计算归一化坐标并射线拾取"
RC->>S : "查询可交互对象集合"
S-->>RC : "返回命中对象"
RC-->>C : "返回交点与对象"
alt "命中有效对象"
C->>C : "生成Canvas纹理"
C->>P : "创建Sprite并定位"
C->>C : "聚焦目标模型"
else "未命中"
C->>C : "隐藏弹窗"
end
```

图表来源
- [ThreeScene.vue:546-599](file://src/components/ThreeScene.vue#L546-L599)
- [ThreeScene.vue:601-639](file://src/components/ThreeScene.vue#L601-L639)

### 初始化流程图：场景与渲染器
```mermaid
flowchart TD
Start(["组件挂载"]) --> InitScene["initScene 初始化"]
InitScene --> CreateScene["创建 Scene 与背景/雾"]
CreateScene --> AddGroups["添加公共/外部/内部组"]
AddGroups --> CreateCamera["创建 PerspectiveCamera 并设置初始位置"]
CreateCamera --> CreateRenderer["创建 WebGLRenderer 并配置抗锯齿/阴影/sRGB"]
CreateRenderer --> AddControls["创建 OrbitControls 并启用阻尼"]
AddControls --> CreateLights["创建 AmbientLight 与 DirectionalLight 并开启阴影"]
CreateLights --> CreateGround["创建地面与水面材质并加入场景"]
CreateGround --> Decorations["创建装饰元素道路/绿化/油罐/路灯/集装箱"]
Decorations --> Particles["创建粒子系统"]
Particles --> Placeholders["创建内部场景占位符"]
Placeholders --> Loader["创建 LoadingManager 与 GLTFLoader"]
Loader --> LoadModels["异步加载多个 .glb 模型并加入对应组"]
LoadModels --> Animate["启动动画循环"]
Animate --> End(["渲染循环运行"])
```

图表来源
- [ThreeScene.vue:169-518](file://src/components/ThreeScene.vue#L169-L518)
- [ThreeScene.vue:656-667](file://src/components/ThreeScene.vue#L656-L667)