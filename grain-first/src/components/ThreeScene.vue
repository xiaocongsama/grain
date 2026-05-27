<template>
  <div class="three-container" ref="container">
    <!-- 💡 加载遮罩层 -->
    <Transition name="fade">
      <div v-if="isLoading" class="loading-overlay">
        <div class="loading-content">
          <div class="loading-title">智慧粮仓系统加载中</div>
          <div class="progress-container">
            <div class="progress-bar" :style="{ width: loadingProgress + '%' }"></div>
          </div>
          <div class="progress-text">{{ loadingProgress }}%</div>
          <dv-decoration-6 style="width:300px;height:30px;margin-top:20px;" />
        </div>
      </div>
    </Transition>

    <!-- 💡 UI 按钮层 -->
    <div class="ui-controls">
      <button class="btn-tech" @click="handlePanorama">
        <span class="icon">🌐</span> 全景
      </button>
      <button class="btn-tech" @click="handleToggleInternal">
        <span class="icon">{{ isInternal ? '🏢' : '📦' }}</span> 
        {{ isInternal ? '显示外观' : '存储内部' }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref, onUnmounted } from 'vue';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import gsap from 'gsap';

const container = ref<HTMLElement | null>(null);
let scene: THREE.Scene;
let camera: THREE.PerspectiveCamera;
let renderer: THREE.WebGLRenderer;
let controls: OrbitControls;
let animationId: number;
let industrialSilo: THREE.Group | null = null;
const raycaster = new THREE.Raycaster();
const mouse = new THREE.Vector2();
let particlesMesh: THREE.Points | null = null;

// 加载状态管理
const isLoading = ref(true);
const loadingProgress = ref(0);

// 状态管理
const isInternal = ref(false);
const commonModelsGroup = new THREE.Group(); // 始终显示的公共环境
const externalSiloGroup = new THREE.Group(); // 粮仓外观组
const internalSiloGroup = new THREE.Group(); // 粮仓内部组

// 💡 快速修改位置的配置对象 - 按照图片布局
const modelConfigs = {
  grainSilo1: {
    id: 'silo-01',
    name: 'A-01 储粮仓',
    info: '存粮: 小麦 | 储量: 2500t\n温度: 22.5°C | 湿度: 55%',
    x: -80, z: 50, scale: 95 
  },
  grainSilo2: {
    id: 'silo-02',
    name: 'A-02 储粮仓',
    info: '存粮: 稻谷 | 储量: 1800t\n温度: 21.0°C | 湿度: 58%',
    x: 0, z: 50, scale: 95 
  },
  industrialSilo: {
    id: 'silo-03',
    name: 'B-01 工业料仓',
    info: '物料: 饲料 | 储量: 1200t\n状态: 自动运行中',
    x: 80, z: 50, scale: 95 
  }
};

// 💡 辅助方法：创建工业油罐
const createIndustrialTank = (x: number, z: number, r: number, h: number) => {
  const group = new THREE.Group();
  
  // 罐体
  const tankGeo = new THREE.CylinderGeometry(r, r, h, 32);
  const tankMat = new THREE.MeshStandardMaterial({ color: 0xeeeeee, roughness: 0.3, metalness: 0.5 });
  const tank = new THREE.Mesh(tankGeo, tankMat);
  tank.position.y = h / 2;
  tank.castShadow = true;
  tank.receiveShadow = true;
  group.add(tank);

  // 罐顶（圆锥感）
  const topGeo = new THREE.CylinderGeometry(r * 0.8, r, h * 0.1, 32);
  const top = new THREE.Mesh(topGeo, tankMat);
  top.position.y = h + (h * 0.05);
  group.add(top);

  // 底部支撑
  const baseGeo = new THREE.CylinderGeometry(r * 1.05, r * 1.05, 2, 32);
  const baseMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8 });
  const base = new THREE.Mesh(baseGeo, baseMat);
  base.position.y = 1;
  group.add(base);

  group.position.set(x, 0, z);
  commonModelsGroup.add(group);
};

// 💡 辅助方法：创建集装箱堆栈
const createContainerStack = (x: number, z: number, count: number) => {
  const colors = [0x3b82f6, 0xef4444, 0x10b981, 0xf59e0b, 0x6366f1];
  for (let i = 0; i < count; i++) {
    const w = 40, h = 16, d = 16;
    const row = i % 2;
    const level = Math.floor(i / 2);
    
    const geo = new THREE.BoxGeometry(w, h, d);
    const mat = new THREE.MeshStandardMaterial({ 
      color: colors[i % colors.length],
      roughness: 0.6,
      metalness: 0.3
    });
    const container = new THREE.Mesh(geo, mat);
    container.position.set(x, h / 2 + level * h, z + row * (d + 2));
    container.castShadow = true;
    container.receiveShadow = true;
    commonModelsGroup.add(container);
  }
};

// 💡 辅助方法：创建路灯
const createStreetLight = (x: number, z: number, rotation: number = 0) => {
  const group = new THREE.Group();
  
  // 灯杆
  const poleGeo = new THREE.CylinderGeometry(1, 1.5, 60, 8);
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x334155 });
  const pole = new THREE.Mesh(poleGeo, poleMat);
  pole.position.y = 30;
  group.add(pole);

  // 灯头
  const headGeo = new THREE.BoxGeometry(10, 2, 4);
  const head = new THREE.Mesh(headGeo, poleMat);
  head.position.set(4, 60, 0);
  group.add(head);

  // 灯光感
  const lightGeo = new THREE.SphereGeometry(1.5, 16, 16);
  const lightMat = new THREE.MeshBasicMaterial({ color: 0xffffee });
  const light = new THREE.Mesh(lightGeo, lightMat);
  light.position.set(8, 59, 0);
  group.add(light);

  group.position.set(x, 0, z);
  group.rotation.y = rotation;
  commonModelsGroup.add(group);
};

// 存储可交互的模型及其对应的弹出框
const interactiveModels: THREE.Object3D[] = [];
let activePopup: THREE.Sprite | null = null;

// 📸 相机初始状态，用于全景返回
const initialCameraPos = new THREE.Vector3(400, 300, 400);
const initialTargetPos = new THREE.Vector3(0, 0, 0);

const initScene = () => {
  if (!container.value) return;

  // Scene - 浅蓝色调背景
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0xbcccd9);
  // 扩大雾气的范围，让可视距离更远
  scene.fog = new THREE.Fog(0xbcccd9, 300, 1500);

  // 添加组到场景
  scene.add(commonModelsGroup);
  scene.add(externalSiloGroup);
  scene.add(internalSiloGroup);
  internalSiloGroup.visible = false;

  // Camera - 调整相机视角以匹配图片
  camera = new THREE.PerspectiveCamera(
    45,
    container.value.clientWidth / container.value.clientHeight,
    1,
    5000
  );
  camera.position.copy(initialCameraPos);
  camera.lookAt(initialTargetPos);

  // Renderer
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setSize(container.value.clientWidth, container.value.clientHeight);
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  container.value.appendChild(renderer.domElement);

  // Controls
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.05;
  controls.maxPolarAngle = Math.PI / 2 * 0.95; // 限制不能旋转到地面以下
  controls.minDistance = 100; // 限制最小缩放距离
  controls.maxDistance = 1200; // 限制最大缩放距离

  // Lights - 模拟图片中的明亮日光
  const ambientLight = new THREE.AmbientLight(0xffffff, 1.0);
  scene.add(ambientLight);

  const directionalLight = new THREE.DirectionalLight(0xffffff, 1.2);
  directionalLight.position.set(200, 400, 200);
  directionalLight.castShadow = true;
  directionalLight.shadow.mapSize.width = 4096;
  directionalLight.shadow.mapSize.height = 4096;
  directionalLight.shadow.camera.left = -500;
  directionalLight.shadow.camera.right = 300;
  directionalLight.shadow.camera.top = 500;
  directionalLight.shadow.camera.bottom = -500;
  scene.add(directionalLight);

  // 1. 地面 - 扩大的科技风地面
  const groundSize = 3000;
  const groundGeometry = new THREE.PlaneGeometry(groundSize, groundSize);
  const groundMaterial = new THREE.MeshStandardMaterial({ 
    color: 0xeef2f5,
    roughness: 0.3,
    metalness: 0.2,
    side: THREE.DoubleSide
  });
  const ground = new THREE.Mesh(groundGeometry, groundMaterial);
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  scene.add(ground);

  // 2. 细致的科技网格线 - 覆盖全场景
  const gridHelper = new THREE.GridHelper(groundSize, 150, 0x8899aa, 0xccddee);
  gridHelper.position.y = 0.1;
  gridHelper.material.transparent = true;
  gridHelper.material.opacity = 0.2;
  scene.add(gridHelper);

  // 💡 2.5 水域区域 (模拟码头)
  const waterGeo = new THREE.PlaneGeometry(groundSize, 1000);
  const waterMat = new THREE.MeshStandardMaterial({
    color: 0x5588aa,
    transparent: true,
    opacity: 0.6,
    roughness: 0.1,
    metalness: 0.8
  });
  const water = new THREE.Mesh(waterGeo, waterMat);
  water.rotation.x = -Math.PI / 2;
  water.position.set(0, -2, 1000); // 放在后方
  scene.add(water);

  // 3. 科技风装饰块
  for (let i = 0; i < 60; i++) {
    const size = Math.random() * 150 + 50;
    const boxGeo = new THREE.PlaneGeometry(size, size);
    const boxMat = new THREE.MeshBasicMaterial({
      color: i % 2 === 0 ? 0xccddee : 0xddeeff,
      transparent: true,
      opacity: 0.1,
      side: THREE.DoubleSide
    });
    const box = new THREE.Mesh(boxGeo, boxMat);
    box.rotation.x = -Math.PI / 2;
    box.position.set(
      (Math.random() - 0.5) * groundSize,
      0.05,
      (Math.random() - 0.5) * groundSize
    );
    scene.add(box);
  }

  // 💡 3.5 添加草坪/绿化带装饰 (科技感色调)
  const createGreenZone = (w: number, d: number, x: number, z: number) => {
    const geo = new THREE.PlaneGeometry(w, d);
    const mat = new THREE.MeshStandardMaterial({ 
      color: 0xc1d8c1,
      roughness: 0.8,
      metalness: 0.1,
      side: THREE.DoubleSide
    });
    const zone = new THREE.Mesh(geo, mat);
    zone.rotation.x = -Math.PI / 2;
    zone.position.set(x, 0.08, z);
    scene.add(zone);
    
    // 添加一些简单的低多边形小草丛/灌木 (小立方体)
    for (let i = 0; i < 15; i++) {
      const s = Math.random() * 5 + 2;
      const bushGeo = new THREE.BoxGeometry(s, s, s);
      const bushMat = new THREE.MeshStandardMaterial({ color: 0x88aa88 });
      const bush = new THREE.Mesh(bushGeo, bushMat);
      bush.position.set(
        x + (Math.random() - 0.5) * w,
        s / 2 + 0.1,
        z + (Math.random() - 0.5) * d
      );
      scene.add(bush);
    }
  };

  createGreenZone(400, 100, 0, -250); // 后方绿化
  createGreenZone(100, 300, 400, 0); // 右侧绿化

  // 💡 辅助方法：创建占位长方体
  const createBoxPlaceholder = (w: number, h: number, d: number, color: number, x: number, z: number, label: string, group: THREE.Group) => {
    const geo = new THREE.BoxGeometry(w, h, d);
    const mat = new THREE.MeshStandardMaterial({ color: color, roughness: 0.7, metalness: 0.2 });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(x, h / 2, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.name = label;
    group.add(mesh);
    return mesh;
  };

  // 按照图片添加占位符
  // 后面三个位置使用 grain_sector.glb 模型替换（在 loadModel 定义后加载）
  // 两个厂房使用 tanr_makina_factory_building.glb 模型替换（在 loadModel 定义后加载）
  // 办公楼使用 building_05.glb 模型替换（在 loadModel 定义后加载）
  

  // 💡 5. 添加马路
  const createRoad = (w: number, d: number, x: number, z: number, rotation: number = 0) => {
    const roadGeo = new THREE.PlaneGeometry(w, d);
    const roadMat = new THREE.MeshStandardMaterial({ 
      color: 0x333333, 
      roughness: 0.8,
      metalness: 0.1 
    });
    const road = new THREE.Mesh(roadGeo, roadMat);
    road.rotation.x = -Math.PI / 2;
    road.rotation.z = rotation;
    road.position.set(x, 0.1, z); // 略高于地面防止闪烁
    commonModelsGroup.add(road);

    // 添加路面中心虚线
    const lineCount = Math.floor(w / 40);
    for (let i = 0; i < lineCount; i++) {
      const lineGeo = new THREE.PlaneGeometry(15, 2);
      const lineMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5 });
      const line = new THREE.Mesh(lineGeo, lineMat);
      line.rotation.x = -Math.PI / 2;
      line.rotation.z = rotation;
      // 计算虚线位置
      const offset = (i - lineCount / 2) * 40 + 20;
      const lx = x + Math.cos(rotation) * offset;
      const lz = z - Math.sin(rotation) * offset;
      line.position.set(lx, 0.15, lz);
      commonModelsGroup.add(line);
    }
  };

  // 绘制园区道路
  createRoad(1000, 40, 0, 150); // 主横向道路
  createRoad(40, 600, -180, 0, Math.PI / 2); // 纵向道路1
  createRoad(40, 600, 180, 0, Math.PI / 2); // 纵向道路2

  // 💡 5.5 添加场景装饰细节
  // 添加集装箱堆栈
  createContainerStack(-300, 200, 10);
  createContainerStack(300, 100, 6);
  createContainerStack(400, -100, 8);
  
  // 添加工业油罐
  createIndustrialTank(350, 250, 25, 80);
  createIndustrialTank(420, 250, 25, 80);
  createIndustrialTank(-400, -250, 30, 100);


  // 💡 6. 添加粒子特效 (写实风格微尘)
  const particlesGeometry = new THREE.BufferGeometry();
  const count = 2000;
  const positions = new Float32Array(count * 3);
  for (let i = 0; i < count * 3; i++) {
    positions[i] = (Math.random() - 0.5) * 2000;
  }
  particlesGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const particlesMaterial = new THREE.PointsMaterial({
    size: 3,
    color: 0xffffff,
    transparent: true,
    opacity: 0.4,
    blending: THREE.AdditiveBlending,
    sizeAttenuation: true
  });
  particlesMesh = new THREE.Points(particlesGeometry, particlesMaterial);
  scene.add(particlesMesh);

  // 内部模型占位符 (存储状态)
  const createInternalPlaceholders = () => {
    // 为每个粮仓位置创建一个大的半透明方块代表内部
    const configs = Object.values(modelConfigs);
    configs.forEach(cfg => {
      const internalBox = createBoxPlaceholder(60, 80, 60, 0x00ff88, cfg.x, cfg.z, `Internal_${cfg.id}`, internalSiloGroup);
      if (internalBox.material instanceof THREE.MeshStandardMaterial) {
        internalBox.material.transparent = true;
        internalBox.material.opacity = 0.6;
        internalBox.material.emissive = new THREE.Color(0x004422);
      }
    });
  };
  createInternalPlaceholders();

  // 💡 Loading Manager
  const loadingManager = new THREE.LoadingManager();
  loadingManager.onProgress = (url, itemsLoaded, itemsTotal) => {
    loadingProgress.value = Math.floor((itemsLoaded / itemsTotal) * 100);
  };
  loadingManager.onLoad = () => {
    setTimeout(() => {
      isLoading.value = false;
    }, 500); // 稍微延迟一下让动画更顺滑
  };

  // Load Models
  const loader = new GLTFLoader(loadingManager);

  const loadModel = (path: string, config: any, callback?: (model: THREE.Group) => void) => {
    loader.load(path, (gltf) => {
      const model = gltf.scene;
      model.scale.setScalar(config.scale);
      // 根据模型类型设置旋转角度
      if (config.id && config.id.startsWith('factory-')) {
        model.rotation.y = Math.PI / 2; // 厂房旋转90度
      } else {
        model.rotation.y = Math.PI; // 其他模型旋转180度
      }
      const box = new THREE.Box3().setFromObject(model);
      const size = box.getSize(new THREE.Vector3());
      const center = box.getCenter(new THREE.Vector3());
      model.position.set(config.x, -center.y + size.y / 2, config.z);
      model.userData = { id: config.id, name: config.name, info: config.info, sizeY: size.y };
      interactiveModels.push(model);
      
      model.traverse((child) => {
        if ((child as THREE.Mesh).isMesh) {
          child.castShadow = true;
          child.receiveShadow = true;
          const mesh = child as THREE.Mesh;
          if (mesh.material instanceof THREE.MeshStandardMaterial) {
            mesh.material.roughness = 0.5;
          }
        }
      });
      
      // 💡 根据配置决定加入哪个组
      if (config.isCommon) {
        commonModelsGroup.add(model);
      } else {
        externalSiloGroup.add(model);
      }
      
      if (callback) callback(model);
    });
  };
  
  loadModel('/model/grain_silo_1.glb', modelConfigs.grainSilo1);
  loadModel('/model/grain_silo_2.glb', modelConfigs.grainSilo2); // 使用不同的模型增加多样性
  loadModel('/model/industrial_silo.glb', modelConfigs.industrialSilo, (model) => {
    industrialSilo = model;
  });

  // 加载后方三个 sector 模型 - 标记为公共模型
  loadModel('/model/grain_sector.glb', { id: 'sector-01', name: 'C-01 粮食园区', info: '区域: 后方仓储区\n面积: 5000m²\n状态: 运行中', x: -80, z: -50, scale: 35, isCommon: true });
  loadModel('/model/grain_sector.glb', { id: 'sector-02', name: 'C-02 粮食园区', info: '区域: 后方仓储区\n面积: 5000m²\n状态: 运行中', x: 0, z: -50, scale: 35, isCommon: true });
  loadModel('/model/grain_sector.glb', { id: 'sector-03', name: 'C-03 粮食园区', info: '区域: 后方仓储区\n面积: 5000m²\n状态: 运行中', x: 80, z: -50, scale:35, isCommon: true });

  // 兜底：如果没有需要加载的模型，直接跳过加载画面
  setTimeout(() => {
    if (isLoading.value) {
      isLoading.value = false;
    }
  }, 3000);

  animate();
};

// 💡 按钮处理函数
const handlePanorama = () => {
  hidePopup();
  gsap.to(camera.position, {
    x: initialCameraPos.x,
    y: initialCameraPos.y,
    z: initialCameraPos.z,
    duration: 1.5,
    ease: 'power2.inOut'
  });
  gsap.to(controls.target, {
    x: initialTargetPos.x,
    y: initialTargetPos.y,
    z: initialTargetPos.z,
    duration: 1.5,
    ease: 'power2.inOut'
  });
};

const handleToggleInternal = () => {
  isInternal.value = !isInternal.value;
  externalSiloGroup.visible = !isInternal.value;
  internalSiloGroup.visible = isInternal.value;
  hidePopup();
};

const onMouseClick = (event: MouseEvent) => {
  if (!container.value || isInternal.value) return; // 内部模式暂不支持点击弹出

  const rect = container.value.getBoundingClientRect();
  mouse.x = ((event.clientX - rect.left) / container.value.clientWidth) * 2 - 1;
  mouse.y = -((event.clientY - rect.top) / container.value.clientHeight) * 2 + 1;

  raycaster.setFromCamera(mouse, camera);
  const intersects = raycaster.intersectObjects(interactiveModels, true);

  if (intersects.length > 0) {
    let selectedObject = intersects[0].object;
    while (selectedObject.parent && !selectedObject.userData.id) {
      selectedObject = selectedObject.parent;
    }
    if (selectedObject.userData.id) {
      showPopup(selectedObject);
      focusOnModel(selectedObject);
    }
  } else {
    hidePopup();
  }
};

const focusOnModel = (object: THREE.Object3D) => {
  const targetPos = new THREE.Vector3().copy(object.position);
  const sizeY = object.userData.sizeY || 0;
  targetPos.y += sizeY / 2;
  
  // 判断是否为 sector 模型，如果是则从不同方向聚焦
  const isSector = object.userData.id && object.userData.id.startsWith('sector-');
  const cameraOffset = isSector 
    ? new THREE.Vector3(-150, 100, -150)  // sector 模型从相反方向聚焦
    : new THREE.Vector3(150, 100, 150); // 其他模型从原方向聚焦
  
  const newCameraPos = new THREE.Vector3().copy(targetPos).add(cameraOffset);

  gsap.to(camera.position, {
    x: newCameraPos.x,
    y: newCameraPos.y,
    z: newCameraPos.z,
    duration: 1.5,
    ease: 'power2.inOut',
    onUpdate: () => { camera.lookAt(targetPos); }
  });

  gsap.to(controls.target, {
    x: targetPos.x,
    y: targetPos.y,
    z: targetPos.z,
    duration: 1.5,
    ease: 'power2.inOut'
  });
};

const showPopup = (object: THREE.Object3D) => {
  hidePopup();
  const { name, info, sizeY } = object.userData;
  const canvas = document.createElement('canvas');
  canvas.width = 512; canvas.height = 256;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  ctx.fillStyle = 'rgba(16, 23, 42, 0.85)';
  ctx.strokeStyle = '#38bdf8';
  ctx.lineWidth = 4;
  roundRect(ctx, 10, 10, 492, 236, 20, true, true);
  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 36px Arial';
  ctx.fillText(name, 40, 70);
  ctx.strokeStyle = 'rgba(56, 189, 248, 0.4)';
  ctx.beginPath(); ctx.moveTo(40, 90); ctx.lineTo(472, 90); ctx.stroke();
  ctx.fillStyle = '#94a3b8';
  ctx.font = '28px Arial';
  const lines = info.split('\n');
  lines.forEach((line: string, i: number) => { ctx.fillText(line, 40, 140 + i * 45); });

  const texture = new THREE.CanvasTexture(canvas);
  const material = new THREE.SpriteMaterial({ map: texture, transparent: true });
  activePopup = new THREE.Sprite(material);
  activePopup.scale.set(60, 30, 1);
  activePopup.position.copy(object.position);
  activePopup.position.y += sizeY + 20;
  scene.add(activePopup);
};

const hidePopup = () => {
  if (activePopup) {
    scene.remove(activePopup);
    activePopup.material.map?.dispose();
    activePopup.material.dispose();
    activePopup = null;
  }
};

function roundRect(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number, fill: boolean, stroke: boolean) {
  ctx.beginPath();
  ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
  if (fill) ctx.fill();
  if (stroke) ctx.stroke();
}

const animate = () => {
  animationId = requestAnimationFrame(animate);
  controls.update();
  
  // 粒子漂浮动画
  if (particlesMesh) {
    particlesMesh.rotation.y += 0.0005;
    particlesMesh.position.y = Math.sin(Date.now() * 0.001) * 5;
  }

  renderer.render(scene, camera);
};

const handleResize = () => {
  if (!container.value) return;
  camera.aspect = container.value.clientWidth / container.value.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(container.value.clientWidth, container.value.clientHeight);
};

onMounted(() => {
  initScene();
  window.addEventListener('resize', handleResize);
  container.value?.addEventListener('click', onMouseClick);
});

onUnmounted(() => {
  cancelAnimationFrame(animationId);
  window.removeEventListener('resize', handleResize);
  container.value?.removeEventListener('click', onMouseClick);
  renderer.dispose();
});
</script>

<style scoped>
.three-container {
  width: 100%;
  height: 100%;
  outline: none;
  position: relative;
}

/* 💡 加载遮罩层样式 */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: #f0f4f8; /* 浅科技背景色 */
  z-index: 1000;
  display: flex;
  justify-content: center;
  align-items: center;
}

.loading-content {
  text-align: center;
}

.loading-title {
  font-size: 24px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 30px;
  letter-spacing: 2px;
}

.progress-container {
  width: 300px;
  height: 4px;
  background: rgba(0, 0, 0, 0.05);
  border-radius: 2px;
  overflow: hidden;
  margin: 0 auto 10px;
}

.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, #38bdf8, #0ea5e9);
  transition: width 0.3s ease;
}

.progress-text {
  font-size: 18px;
  font-weight: bold;
  color: #0ea5e9;
  font-family: 'Courier New', monospace;
}

/* 动画效果 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.8s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.ui-controls {
  position: absolute;
  bottom: 30px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 20px;
  z-index: 100;
}

.btn-tech {
  background: rgba(16, 23, 42, 0.8);
  border: 1px solid #38bdf8;
  color: #fff;
  padding: 10px 25px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.3s;
  backdrop-filter: blur(5px);
  box-shadow: 0 0 15px rgba(56, 189, 248, 0.2);
}

.btn-tech:hover {
  background: rgba(56, 189, 248, 0.2);
  box-shadow: 0 0 25px rgba(56, 189, 248, 0.4);
  transform: translateY(-2px);
}

.icon {
  font-size: 18px;
}
</style>
