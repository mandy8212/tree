<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>CYBER TREE // 赛博星辰紫色粒子圣诞树</title>
    <!-- 引入 Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- 引入 Google Fonts 科幻字体 -->
    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Noto+Sans+SC:wght@300;400;500;700&display=swap" rel="stylesheet">
    
    <!-- Three.js 核心与后期处理插件 (r128 兼容全局加载) -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/EffectComposer.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/RenderPass.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/ShaderPass.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/shaders/CopyShader.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/shaders/LuminosityHighPassShader.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/postprocessing/UnrealBloomPass.js"></script>

    <!-- MediaPipe Hands 手势识别库 -->
    <script src="https://cdn.jsdelivr.net/npm/@mediapipe/camera_utils/camera_utils.js" crossorigin="anonymous"></script>
    <script src="https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js" crossorigin="anonymous"></script>

    <style>
        * {
            box-sizing: border-box;
            user-select: none;
            -webkit-user-select: none;
        }
        body, html {
            margin: 0;
            padding: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
            background-color: #05020a;
            font-family: 'Noto Sans SC', sans-serif;
            color: #f3e8ff;
        }
        .font-cyber {
            font-family: 'Orbitron', sans-serif;
        }
        #webgl-container {
            position: fixed;
            inset: 0;
            z-index: 1;
            cursor: grab;
        }
        #webgl-container:active {
            cursor: grabbing;
        }

        /* 赛博毛玻璃面板 */
        .cyber-glass {
            background: rgba(18, 8, 36, 0.58);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(168, 85, 247, 0.35);
            box-shadow: 0 8px 32px rgba(88, 28, 135, 0.35), inset 0 0 15px rgba(192, 132, 252, 0.08);
        }

        /* 自定义滑块样式 */
        input[type="range"].cyber-slider {
            -webkit-appearance: none;
            width: 100%;
            height: 5px;
            background: rgba(139, 92, 246, 0.25);
            border-radius: 999px;
            outline: none;
        }
        input[type="range"].cyber-slider::-webkit-slider-thumb {
            -webkit-appearance: none;
            appearance: none;
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background: #e879f9;
            box-shadow: 0 0 10px #d946ef, 0 0 20px #a855f7;
            cursor: pointer;
            transition: transform 0.15s ease;
        }
        input[type="range"].cyber-slider::-webkit-slider-thumb:hover {
            transform: scale(1.25);
        }

        /* 扫描线微弱纹理 */
        .scanlines {
            background: linear-gradient(
                to bottom,
                rgba(255,255,255,0),
                rgba(255,255,255,0) 50%,
                rgba(168, 85, 247, 0.03) 50%,
                rgba(168, 85, 247, 0.03)
            );
            background-size: 100% 4px;
            pointer-events: none;
        }

        /* 脉冲指示灯 */
        @keyframes pulseGlow {
            0%, 100% { opacity: 1; box-shadow: 0 0 8px #d946ef; }
            50% { opacity: 0.4; box-shadow: 0 0 2px #a855f7; }
        }
        .status-dot {
            animation: pulseGlow 2s infinite;
        }

        /* 赛博发光 MERRY CHRISTMAS 主标题特效 */
        @keyframes shimmerSweep {
            0% { background-position: 200% center; }
            100% { background-position: -200% center; }
        }
        .merry-christmas-title {
            background: linear-gradient(
                105deg,
                #bae6fd 0%,
                #c084fc 25%,
                #ffffff 48%,
                #e879f9 55%,
                #93c5fd 78%,
                #f3e8ff 100%
            );
            background-size: 220% auto;
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            text-shadow:
                0 0 18px rgba(168, 85, 247, 0.55),
                0 0 38px rgba(99, 102, 241, 0.45),
                0 0 65px rgba(217, 70, 239, 0.35);
            animation: shimmerSweep 6s linear infinite;
            transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), filter 0.28s ease;
        }
        .merry-christmas-wrap {
            transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), filter 0.28s ease;
            transform-origin: left bottom;
        }

        /* 隐藏视频原始元素，只显示绘制骨骼后的镜像画布 */
        #input-video {
            display: none;
        }
        #hand-canvas {
            transform: scaleX(-1); /* 镜像翻转更符合直觉 */
        }
    </style>
</head>
<body>

    <!-- 3D WebGL 主画布容器 -->
    <div id="webgl-container"></div>

    <!-- 轻微赛博扫描线叠加层 -->
    <div class="fixed inset-0 scanlines z-10"></div>

    <!-- 顶部标题与状态栏 -->
    <header class="fixed top-4 left-4 right-4 z-20 flex flex-wrap items-start justify-between gap-3 pointer-events-none">
        <!-- 左侧标题 -->
        <div class="cyber-glass rounded-2xl px-4 py-3 pointer-events-auto">
            <div class="flex items-center gap-2.5">
                <span class="w-2.5 h-2.5 rounded-full bg-fuchsia-400 status-dot"></span>
                <h1 class="font-cyber text-base sm:text-xl font-bold tracking-wider bg-gradient-to-r from-purple-200 via-fuchsia-300 to-purple-400 bg-clip-text text-transparent">
                    CYBER TREE // NEBULA
                </h1>
            </div>
            <p class="text-xs text-purple-200/80 mt-1 tracking-wide">
                赛博星辰紫色粒子圣诞树 · 空间手势全息交互
            </p>
        </div>

        <!-- 右侧手势状态指示胶囊 -->
        <div class="cyber-glass rounded-2xl px-4 py-2.5 pointer-events-auto flex items-center gap-3">
            <div class="text-right">
                <div class="text-[11px] uppercase tracking-widest text-purple-300/70 font-cyber">GESTURE STATUS</div>
                <div id="gesture-status-text" class="text-xs sm:text-sm font-medium text-fuchsia-300">
                    正在初始化摄像头追踪...
                </div>
            </div>
            <button id="toggle-hud-btn" title="隐藏/展开控制面板" class="p-2 rounded-xl bg-purple-900/50 hover:bg-purple-700/60 border border-purple-400/30 text-purple-200 transition">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 110-4m0 4v2m0-6V4"></path>
                </svg>
            </button>
        </div>
    </header>

    <!-- 左下方组合区：发光英文 MERRY CHRISTMAS 主视觉标题 + 交互指令指南（垂直叠放不遮挡） -->
    <div id="bottom-left-stack" class="fixed bottom-4 left-4 z-20 flex flex-col items-start gap-3 pointer-events-none max-w-[calc(100vw-13rem)] sm:max-w-lg">
        <!-- 发光英文 MERRY CHRISTMAS 主视觉标题 -->
        <div id="hero-christmas-banner" class="pointer-events-none text-left select-none">
            <div id="merry-christmas-wrap" class="merry-christmas-wrap inline-flex flex-col items-start">
                <div class="flex items-center gap-2 mb-1 opacity-85">
                    <span class="font-cyber text-[9px] sm:text-[11px] tracking-[0.28em] text-sky-200/90 uppercase">
                        ✦ CYBER STARLIGHT EDITION
                    </span>
                    <span class="h-[1px] w-8 sm:w-14 bg-gradient-to-r from-purple-400 via-fuchsia-400 to-transparent"></span>
                </div>
                <h2 id="merry-christmas-text" class="merry-christmas-title font-cyber font-black text-xl sm:text-3xl md:text-4xl tracking-[0.18em] sm:tracking-[0.22em] uppercase leading-tight">
                    MERRY CHRISTMAS
                </h2>
            </div>
        </div>

        <!-- 交互操作指南悬浮提示卡片 -->
        <div id="guide-panel" class="cyber-glass rounded-2xl p-3.5 max-w-xs hidden sm:block pointer-events-auto transition-opacity duration-300">
            <div class="flex items-center justify-between mb-2">
                <span class="text-xs font-bold tracking-wider text-fuchsia-300 flex items-center gap-1.5">
                    <span>✦</span> 交互指令指南
                </span>
                <button id="close-guide-btn" class="text-purple-300/60 hover:text-white text-xs px-1">✕</button>
            </div>
            <ul class="text-xs text-purple-100/85 space-y-1.5 leading-relaxed">
                <li><span class="text-fuchsia-400 font-semibold">🖐 张开五指：</span>星辰爆发 / 粒子星云扩散</li>
                <li><span class="text-fuchsia-400 font-semibold">✊ 握紧拳头：</span>高能聚拢 / 紫光超频旋转</li>
                <li><span class="text-fuchsia-400 font-semibold">🤏 双指捏合：</span>动态调节圣诞树缩放比例</li>
                <li><span class="text-fuchsia-400 font-semibold">👋 移动手掌：</span>控制 3D 视角旋转与俯仰</li>
                <li class="pt-1 border-t border-purple-500/20 text-purple-300/75">
                    🖱️ 鼠标/触控：拖拽旋转 · 滚轮缩放 · 双击爆发
                </li>
            </ul>
        </div>
    </div>

    <!-- 右侧 HUD 控制面板 -->
    <aside id="hud-panel" class="fixed top-20 right-4 z-20 w-72 sm:w-80 cyber-glass rounded-2xl p-4 space-y-4 transition-all duration-300 max-h-[calc(100vh-14rem)] overflow-y-auto">
        <!-- 摄像头开关与状态 -->
        <div class="flex items-center justify-between pb-3 border-b border-purple-500/25">
            <div>
                <div class="text-xs font-bold text-purple-100">摄像头手势识别</div>
                <div id="cam-subtext" class="text-[11px] text-purple-300/70">MediaPipe 实时追踪</div>
            </div>
            <button id="camera-toggle-btn" class="px-3 py-1.5 rounded-xl text-xs font-medium bg-fuchsia-600/80 hover:bg-fuchsia-500 text-white shadow-lg shadow-fuchsia-600/30 transition">
                开启追踪
            </button>
        </div>

        <!-- 快捷特效触发按钮 -->
        <div>
            <div class="text-xs text-purple-200/80 mb-2 font-medium">星辰能量状态触发</div>
            <div class="grid grid-cols-3 gap-2">
                <button id="btn-normal" class="mode-btn py-2 px-2 rounded-xl text-xs font-medium bg-purple-600/70 border border-fuchsia-400/60 text-white transition">
                    默认形态
                </button>
                <button id="btn-explode" class="mode-btn py-2 px-2 rounded-xl text-xs font-medium bg-purple-950/60 hover:bg-purple-800/60 border border-purple-500/30 text-purple-200 transition">
                    星云爆发
                </button>
                <button id="btn-implode" class="mode-btn py-2 px-2 rounded-xl text-xs font-medium bg-purple-950/60 hover:bg-purple-800/60 border border-purple-500/30 text-purple-200 transition">
                    高能聚拢
                </button>
            </div>
        </div>

        <!-- 参数调节滑块 -->
        <div class="space-y-3">
            <div>
                <div class="flex justify-between text-xs mb-1">
                    <span class="text-purple-200/85">全景蓝紫极光 (Aurora)</span>
                    <span id="val-aurora" class="font-cyber text-fuchsia-300">115%</span>
                </div>
                <input type="range" id="slider-aurora" class="cyber-slider" min="0" max="2.0" step="0.05" value="1.15">
            </div>

            <div>
                <div class="flex justify-between text-xs mb-1">
                    <span class="text-purple-200/85">星辰辉光强度 (Bloom)</span>
                    <span id="val-bloom" class="font-cyber text-fuchsia-300">1.65</span>
                </div>
                <input type="range" id="slider-bloom" class="cyber-slider" min="0.4" max="3.0" step="0.05" value="1.65">
            </div>

            <div>
                <div class="flex justify-between text-xs mb-1">
                    <span class="text-purple-200/85">粒子扩散度 (Scatter)</span>
                    <span id="val-scatter" class="font-cyber text-fuchsia-300">0.00</span>
                </div>
                <input type="range" id="slider-scatter" class="cyber-slider" min="0" max="1" step="0.01" value="0">
            </div>

            <div>
                <div class="flex justify-between text-xs mb-1">
                    <span class="text-purple-200/85">自转星轨速度 (Spin)</span>
                    <span id="val-speed" class="font-cyber text-fuchsia-300">1.0x</span>
                </div>
                <input type="range" id="slider-speed" class="cyber-slider" min="0" max="3.5" step="0.1" value="1.0">
            </div>
        </div>

        <!-- 赛博紫调配色预设与视角重置 -->
        <div>
            <div class="flex items-center justify-between mb-2">
                <span class="text-xs text-purple-200/80 font-medium">光谱配色方案</span>
                <button id="btn-reset-view" class="text-[11px] text-fuchsia-300 hover:text-white underline underline-offset-2 transition">
                    重置视角
                </button>
            </div>
            <div class="grid grid-cols-3 gap-2">
                <button data-theme="cyberPurple" class="theme-btn py-1.5 px-2 rounded-xl text-[11px] font-medium bg-purple-800/80 border border-fuchsia-400 text-white transition">
                    赛博幻紫
                </button>
                <button data-theme="deepNebula" class="theme-btn py-1.5 px-2 rounded-xl text-[11px] font-medium bg-purple-950/60 border border-purple-500/30 text-purple-200 hover:bg-purple-800/50 transition">
                    暗夜星云
                </button>
                <button data-theme="auroraPink" class="theme-btn py-1.5 px-2 rounded-xl text-[11px] font-medium bg-purple-950/60 border border-purple-500/30 text-purple-200 hover:bg-purple-800/50 transition">
                    极光粉紫
                </button>
            </div>
        </div>
    </aside>

    <!-- 右下角摄像头手部骨骼可视化预览窗 -->
    <div id="camera-preview-box" class="fixed bottom-4 right-4 z-20 cyber-glass rounded-2xl overflow-hidden transition-all duration-300 w-44 h-32 sm:w-52 sm:h-40 flex flex-col">
        <div class="px-2.5 py-1 bg-purple-950/80 border-b border-purple-500/30 flex items-center justify-between text-[10px] text-purple-200">
            <span class="flex items-center gap-1.5">
                <span id="cam-led" class="w-1.5 h-1.5 rounded-full bg-gray-400"></span>
                <span>手势传感器视窗</span>
            </span>
            <button id="minimize-cam-btn" class="hover:text-fuchsia-300 px-1" title="折叠/展开视窗">_</button>
        </div>
        <div class="relative flex-1 bg-black/70 flex items-center justify-center overflow-hidden">
            <video id="input-video" playsinline></video>
            <canvas id="hand-canvas" class="w-full h-full object-cover"></canvas>
            <div id="cam-placeholder" class="absolute inset-0 flex flex-col items-center justify-center text-center p-2 text-[11px] text-purple-300/75">
                <span>未连接摄像头</span>
                <span class="text-[10px] text-purple-400/60 mt-0.5">可使用鼠标/触控交互</span>
            </div>
        </div>
    </div>

    <!-- 提示消息框 (替代 alert) -->
    <div id="toast-box" class="fixed top-20 left-1/2 -translate-x-1/2 z-50 pointer-events-none opacity-0 transition-opacity duration-300">
        <div class="cyber-glass px-4 py-2 rounded-full text-xs text-fuchsia-200 border border-fuchsia-400/50 shadow-lg">
            <span id="toast-msg">提示信息</span>
        </div>
    </div>

    <script>
        /**
         * ============================================================================
         * 1. 全局状态与配置管理
         * ============================================================================
         */
        const CONFIG = {
            treeParticleCount: 4800,     // 圣诞树主体螺旋粒子数
            ribbonParticleCount: 1400,   // 螺旋能量光带粒子数
            starDustCount: 1800,         // 深空星辰背景粒子数
            treeHeight: 16,              // 圣诞树总高度
            treeBaseRadius: 6.2,         // 圣诞树底部最大半径
            themes: {
                cyberPurple: {
                    primary: new THREE.Color('#a855f7'),
                    secondary: new THREE.Color('#c084fc'),
                    deep: new THREE.Color('#4c1d95'),
                    highlight: new THREE.Color('#f3e8ff'),
                    accent: new THREE.Color('#e879f9'),
                    bgFog: 0x06020d
                },
                deepNebula: {
                    primary: new THREE.Color('#7e22ce'),
                    secondary: new THREE.Color('#6366f1'),
                    deep: new THREE.Color('#1e1b4b'),
                    highlight: new THREE.Color('#ddd6fe'),
                    accent: new THREE.Color('#a855f7'),
                    bgFog: 0x030108
                },
                auroraPink: {
                    primary: new THREE.Color('#d946ef'),
                    secondary: new THREE.Color('#f472b6'),
                    deep: new THREE.Color('#701a75'),
                    highlight: new THREE.Color('#fdf4ff'),
                    accent: new THREE.Color('#c084fc'),
                    bgFog: 0x0a0210
                }
            }
        };

        const STATE = {
            currentTheme: 'cyberPurple',
            // 目标控制值（平滑插值用）
            targetScatter: 0.0,      // 0: 正常圣诞树, 1: 完全爆发扩散, -0.35: 高能聚拢
            currentScatter: 0.0,
            targetScale: 1.0,        // 整体缩放比例
            currentScale: 1.0,
            targetRotYSpeed: 0.35,   // Y轴基础旋转速度
            currentRotYSpeed: 0.35,
            targetTiltX: 0.05,       // X轴俯仰角
            currentTiltX: 0.05,
            targetManualRotY: 0.0,   // 手势/鼠标附加的水平偏转角度
            currentManualRotY: 0.0,
            bloomStrength: 1.65,
            auroraIntensity: 1.15,
            spinMultiplier: 1.0,
            // 交互状态
            isCameraActive: false,
            handDetected: false,
            gestureName: '鼠标/触控自由模式',
            isDragging: false,
            prevMouseX: 0,
            prevMouseY: 0
        };

        // 显示非阻塞提示信息
        let toastTimer = null;
        function showToast(msg) {
            const box = document.getElementById('toast-box');
            const text = document.getElementById('toast-msg');
            text.textContent = msg;
            box.style.opacity = '1';
            clearTimeout(toastTimer);
            toastTimer = setTimeout(() => {
                box.style.opacity = '0';
            }, 2800);
        }

        /**
         * ============================================================================
         * 2. THREE.JS 3D 场景与 UNREAL BLOOM 后期渲染管线
         * ============================================================================
         */
        const container = document.getElementById('webgl-container');
        const scene = new THREE.Scene();
        scene.fog = new THREE.FogExp2(CONFIG.themes.cyberPurple.bgFog, 0.022);

        const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 200);
        camera.position.set(0, 2.5, 25);
        camera.lookAt(0, 0.5, 0);

        const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.toneMapping = THREE.ReinhardToneMapping;
        container.appendChild(renderer.domElement);

        // 后期处理：RenderPass + UnrealBloomPass（赛博霓虹发光核心）
        const renderScene = new THREE.RenderPass(scene, camera);
        const bloomPass = new THREE.UnrealBloomPass(
            new THREE.Vector2(window.innerWidth, window.innerHeight),
            STATE.bloomStrength, // 发光强度
            0.65,                // 发光半径
            0.12                 // 亮度阈值
        );

        const composer = new THREE.EffectComposer(renderer);
        composer.addPass(renderScene);
        composer.addPass(bloomPass);

        // 程序化生成柔和发光圆形星芒纹理（无需外部图片资源）
        function createGlowParticleTexture() {
            const canvas = document.createElement('canvas');
            canvas.width = 64;
            canvas.height = 64;
            const ctx = canvas.getContext('2d');
            const gradient = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
            gradient.addColorStop(0, 'rgba(255, 255, 255, 1)');
            gradient.addColorStop(0.25, 'rgba(243, 232, 255, 0.85)');
            gradient.addColorStop(0.55, 'rgba(168, 85, 247, 0.35)');
            gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
            ctx.fillStyle = gradient;
            ctx.fillRect(0, 0, 64, 64);
            return new THREE.CanvasTexture(canvas);
        }
        const glowTexture = createGlowParticleTexture();

        // 圣诞树总容器组（方便整体旋转、缩放与俯仰）
        const treeGroup = new THREE.Group();
        treeGroup.position.y = -0.8;
        scene.add(treeGroup);

        /**
         * ============================================================================
         * 3. 构建赛博星辰紫色粒子圣诞树各层组件
         * ============================================================================
         */
        // 存储粒子原始形态坐标与爆发星云坐标
        let treeGeometry, treeMaterial, treePoints;
        const treeBasePositions = new Float32Array(CONFIG.treeParticleCount * 3);
        const treeExplodePositions = new Float32Array(CONFIG.treeParticleCount * 3);
        const treePhases = new Float32Array(CONFIG.treeParticleCount);
        const treeColorRatios = new Float32Array(CONFIG.treeParticleCount);

        function initTreeParticles() {
            treeGeometry = new THREE.BufferGeometry();
            const positions = new Float32Array(CONFIG.treeParticleCount * 3);
            const colors = new Float32Array(CONFIG.treeParticleCount * 3);

            const halfH = CONFIG.treeHeight / 2;

            for (let i = 0; i < CONFIG.treeParticleCount; i++) {
                const i3 = i * 3;
                // 归一化高度 t: 0(树底) -> 1(树顶)
                // 使用幂函数让底部粒子略密集，呈现饱满塔松轮廓
                const t = Math.pow(Math.random(), 0.85);
                const y = t * CONFIG.treeHeight - halfH;

                // 树层波浪起伏感（模拟层叠松枝）
                const layerWave = 1.0 + 0.14 * Math.sin(t * Math.PI * 12.0);
                const maxR = (1.0 - t) * CONFIG.treeBaseRadius * layerWave;

                // 螺旋分布 + 内部体积填充
                const spiralAngle = t * Math.PI * 18.0 + (i % 5) * ((Math.PI * 2) / 5) + (Math.random() - 0.5) * 0.65;
                const radiusFill = Math.pow(Math.random(), 0.45); // 偏向外壳发光轮廓
                const r = maxR * radiusFill;

                const x = Math.cos(spiralAngle) * r;
                const z = Math.sin(spiralAngle) * r;

                treeBasePositions[i3] = x;
                treeBasePositions[i3 + 1] = y;
                treeBasePositions[i3 + 2] = z;

                positions[i3] = x;
                positions[i3 + 1] = y;
                positions[i3 + 2] = z;

                // 预设星云爆发目标位置（球形星系漩涡扩散）
                const expRadius = 9.0 + Math.random() * 18.0;
                const theta = Math.random() * Math.PI * 2;
                const phi = Math.acos(2 * Math.random() - 1);
                treeExplodePositions[i3] = expRadius * Math.sin(phi) * Math.cos(theta);
                treeExplodePositions[i3 + 1] = expRadius * Math.cos(phi) * 0.65; // 略扁平星系盘
                treeExplodePositions[i3 + 2] = expRadius * Math.sin(phi) * Math.sin(theta);

                treePhases[i] = Math.random() * Math.PI * 2;
                treeColorRatios[i] = Math.random();
            }

            treeGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
            treeGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

            treeMaterial = new THREE.PointsMaterial({
                size: 0.28,
                map: glowTexture,
                vertexColors: true,
                transparent: true,
                opacity: 0.92,
                blending: THREE.AdditiveBlending,
                depthWrite: false
            });

            treePoints = new THREE.Points(treeGeometry, treeMaterial);
            treeGroup.add(treePoints);
        }

        // 双螺旋赛博能量光带（高亮度流光粒子）
        let ribbonGeometry, ribbonPoints;
        const ribbonBasePositions = new Float32Array(CONFIG.ribbonParticleCount * 3);
        const ribbonExplodePositions = new Float32Array(CONFIG.ribbonParticleCount * 3);

        function initSpiralRibbon() {
            ribbonGeometry = new THREE.BufferGeometry();
            const positions = new Float32Array(CONFIG.ribbonParticleCount * 3);
            const colors = new Float32Array(CONFIG.ribbonParticleCount * 3);
            const halfH = CONFIG.treeHeight / 2;

            for (let i = 0; i < CONFIG.ribbonParticleCount; i++) {
                const i3 = i * 3;
                const strand = i % 2; // 双螺旋流光带
                const t = (i / CONFIG.ribbonParticleCount);
                const y = t * CONFIG.treeHeight - halfH;
                const r = (1.0 - t) * (CONFIG.treeBaseRadius + 0.35);
                const angle = t * Math.PI * 10.0 + strand * Math.PI + (Math.random() - 0.5) * 0.18;

                const x = Math.cos(angle) * r;
                const z = Math.sin(angle) * r;

                ribbonBasePositions[i3] = x;
                ribbonBasePositions[i3 + 1] = y;
                ribbonBasePositions[i3 + 2] = z;

                positions[i3] = x;
                positions[i3 + 1] = y;
                positions[i3 + 2] = z;

                // 爆发位置
                const expR = 12.0 + Math.random() * 14.0;
                const a = angle * 1.5;
                ribbonExplodePositions[i3] = Math.cos(a) * expR;
                ribbonExplodePositions[i3 + 1] = (Math.random() - 0.5) * 10.0;
                ribbonExplodePositions[i3 + 2] = Math.sin(a) * expR;
            }

            ribbonGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
            ribbonGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

            const ribbonMaterial = new THREE.PointsMaterial({
                size: 0.36,
                map: glowTexture,
                vertexColors: true,
                transparent: true,
                opacity: 1.0,
                blending: THREE.AdditiveBlending,
                depthWrite: false
            });

            ribbonPoints = new THREE.Points(ribbonGeometry, ribbonMaterial);
            treeGroup.add(ribbonPoints);
        }

        // 树顶璀璨八芒星/多面体星辰核心 + 旋转全息光环
        const topperGroup = new THREE.Group();
        topperGroup.position.set(0, CONFIG.treeHeight / 2 + 0.65, 0);
        treeGroup.add(topperGroup);

        let starCoreMesh, starOuterMesh, starHaloRing1, starHaloRing2;
        function initTreeTopper() {
            // 核心发光二十面体
            const coreGeo = new THREE.OctahedronGeometry(0.68, 0);
            const coreMat = new THREE.MeshBasicMaterial({
                color: 0xf3e8ff,
                wireframe: false
            });
            starCoreMesh = new THREE.Mesh(coreGeo, coreMat);
            topperGroup.add(starCoreMesh);

            // 交错星芒外壳（旋转四面体组合形成八芒星立体结构）
            const outerGeo = new THREE.OctahedronGeometry(1.05, 0);
            const outerMat = new THREE.MeshBasicMaterial({
                color: 0xe879f9,
                wireframe: true,
                transparent: true,
                opacity: 0.85
            });
            starOuterMesh = new THREE.Mesh(outerGeo, outerMat);
            starOuterMesh.rotation.y = Math.PI / 4;
            topperGroup.add(starOuterMesh);

            // 赛博双轨道星环
            const ringGeo1 = new THREE.TorusGeometry(1.45, 0.025, 16, 64);
            const ringMat1 = new THREE.MeshBasicMaterial({
                color: 0xc084fc,
                transparent: true,
                opacity: 0.75
            });
            starHaloRing1 = new THREE.Mesh(ringGeo1, ringMat1);
            starHaloRing1.rotation.x = Math.PI / 3;
            topperGroup.add(starHaloRing1);

            const ringGeo2 = new THREE.TorusGeometry(1.85, 0.018, 16, 64);
            const ringMat2 = new THREE.MeshBasicMaterial({
                color: 0xa855f7,
                transparent: true,
                opacity: 0.55
            });
            starHaloRing2 = new THREE.Mesh(ringGeo2, ringMat2);
            starHaloRing2.rotation.x = -Math.PI / 3;
            topperGroup.add(starHaloRing2);
        }

        // 底部全息能量波纹光环阵列
        const baseRingsGroup = new THREE.Group();
        baseRingsGroup.position.y = -CONFIG.treeHeight / 2 - 0.3;
        treeGroup.add(baseRingsGroup);

        const baseRings = [];
        let holoTextRingMesh = null;

        function createHoloTextTexture() {
            const canvas = document.createElement('canvas');
            canvas.width = 2048;
            canvas.height = 160;
            const ctx = canvas.getContext('2d');

            ctx.clearRect(0, 0, canvas.width, canvas.height);

            // 上下全息扫描细边框线
            const lineGrad = ctx.createLinearGradient(0, 0, canvas.width, 0);
            lineGrad.addColorStop(0, 'rgba(56, 189, 248, 0.35)');
            lineGrad.addColorStop(0.5, 'rgba(232, 121, 249, 0.75)');
            lineGrad.addColorStop(1, 'rgba(56, 189, 248, 0.35)');
            ctx.fillStyle = lineGrad;
            ctx.fillRect(0, 18, canvas.width, 3);
            ctx.fillRect(0, canvas.height - 21, canvas.width, 3);

            // 霓虹发光 MERRY CHRISTMAS 重复环形文字
            ctx.font = '900 54px "Orbitron", sans-serif';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';

            const textGrad = ctx.createLinearGradient(0, 0, canvas.width, 0);
            textGrad.addColorStop(0, '#bae6fd');
            textGrad.addColorStop(0.25, '#e879f9');
            textGrad.addColorStop(0.5, '#ffffff');
            textGrad.addColorStop(0.75, '#c084fc');
            textGrad.addColorStop(1, '#bae6fd');

            ctx.shadowColor = '#c084fc';
            ctx.shadowBlur = 18;
            ctx.fillStyle = textGrad;

            const phrase = '★  MERRY CHRISTMAS  ★  MERRY CHRISTMAS  ★  MERRY CHRISTMAS  ';
            ctx.fillText(phrase, canvas.width / 2, canvas.height / 2 + 2);

            const tex = new THREE.CanvasTexture(canvas);
            tex.wrapS = THREE.RepeatWrapping;
            tex.wrapT = THREE.ClampToEdgeWrapping;
            tex.anisotropy = 4;
            return tex;
        }

        function initBaseHologram() {
            const radii = [3.2, 5.0, 6.8, 8.5];
            radii.forEach((r, idx) => {
                const geo = new THREE.RingGeometry(r - 0.04, r + 0.04, 96);
                const mat = new THREE.MeshBasicMaterial({
                    color: idx % 2 === 0 ? 0xa855f7 : 0xe879f9,
                    side: THREE.DoubleSide,
                    transparent: true,
                    opacity: 0.45 - idx * 0.08,
                    blending: THREE.AdditiveBlending
                });
                const mesh = new THREE.Mesh(geo, mat);
                mesh.rotation.x = -Math.PI / 2;
                baseRingsGroup.add(mesh);
                baseRings.push({ mesh, baseRadius: r, speed: (idx % 2 === 0 ? 1 : -1) * (0.2 + idx * 0.1) });
            });

            // 3D 全息环绕立体文字光带 (MERRY CHRISTMAS)
            const holoTex = createHoloTextTexture();
            const textRingGeo = new THREE.CylinderGeometry(7.35, 7.35, 1.15, 128, 1, true);
            const textRingMat = new THREE.MeshBasicMaterial({
                map: holoTex,
                transparent: true,
                opacity: 0.92,
                side: THREE.DoubleSide,
                blending: THREE.AdditiveBlending,
                depthWrite: false
            });
            holoTextRingMesh = new THREE.Mesh(textRingGeo, textRingMat);
            holoTextRingMesh.position.y = 0.85;
            baseRingsGroup.add(holoTextRingMesh);
        }

        // 深空宇宙漂浮星辰粒子背景
        let starDustGeometry, starDustPoints;
        function initStarDustBackground() {
            starDustGeometry = new THREE.BufferGeometry();
            const positions = new Float32Array(CONFIG.starDustCount * 3);
            const colors = new Float32Array(CONFIG.starDustCount * 3);

            for (let i = 0; i < CONFIG.starDustCount; i++) {
                const i3 = i * 3;
                positions[i3] = (Math.random() - 0.5) * 90;
                positions[i3 + 1] = (Math.random() - 0.5) * 65;
                positions[i3 + 2] = (Math.random() - 0.5) * 90 - 10;
            }

            starDustGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
            starDustGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));

            const mat = new THREE.PointsMaterial({
                size: 0.24,
                map: glowTexture,
                vertexColors: true,
                transparent: true,
                opacity: 0.75,
                blending: THREE.AdditiveBlending,
                depthWrite: false
            });

            starDustPoints = new THREE.Points(starDustGeometry, mat);
            scene.add(starDustPoints);
        }

        /**
         * ============================================================================
         * 3.5 全景 360° 蓝紫色极光背景（Full-Screen Blue-Purple Aurora Sky Dome）
         * ============================================================================
         */
        const auroraUniforms = {
            uTime: { value: 0 },
            uIntensity: { value: STATE.auroraIntensity },
            uSurge: { value: 0.0 }, // 手势星云爆发/高能聚拢时的能量涌动增幅
            uColorDeepBlue: { value: new THREE.Color('#1e3aff') },    // 深邃宝蓝
            uColorElectricBlue: { value: new THREE.Color('#0088ff') },// 电光蓝
            uColorIndigo: { value: new THREE.Color('#5828ff') },      // 靛蓝紫
            uColorNeonViolet: { value: new THREE.Color('#9d00ff') },  // 霓虹紫罗兰
            uColorFantasyPurple: { value: new THREE.Color('#c84bff') }// 幻彩紫
        };

        // 360° 全包围极光天空穹顶着色器（铺满从天顶到底部的整个屏幕背景，无黑色空洞）
        const skyDomeVertexShader = `
            varying vec3 vWorldDir;
            varying vec2 vUv;

            void main() {
                vUv = uv;
                vWorldDir = normalize(position);
                gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
            }
        `;

        const skyDomeFragmentShader = `
            uniform float uTime;
            uniform float uIntensity;
            uniform float uSurge;
            uniform vec3 uColorDeepBlue;
            uniform vec3 uColorElectricBlue;
            uniform vec3 uColorIndigo;
            uniform vec3 uColorNeonViolet;
            uniform vec3 uColorFantasyPurple;

            varying vec3 vWorldDir;
            varying vec2 vUv;

            float hash(vec2 p) {
                return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
            }

            float noise(vec2 p) {
                vec2 i = floor(p);
                vec2 f = fract(p);
                vec2 u = f * f * (3.0 - 2.0 * f);
                return mix(
                    mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
                    mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
                    u.y
                );
            }

            float fbm(vec2 p) {
                float v = 0.0;
                float a = 0.5;
                mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
                for (int i = 0; i < 4; i++) {
                    v += a * noise(p);
                    p = rot * p * 2.05;
                    a *= 0.5;
                }
                return v;
            }

            void main() {
                vec3 dir = normalize(vWorldDir);
                float azimuth = atan(dir.z, dir.x); // -PI ~ PI
                float elevation = dir.y;            // -1(底) ~ +1(顶)

                float speed = 0.22 + uSurge * 0.45;
                float t = uTime * speed;

                // 丝绸般流动的极光波浪场（覆盖全视角360度与上下全高度）
                vec2 flowUv = vec2(azimuth * 2.4, elevation * 2.8);
                float wave1 = fbm(flowUv + vec2(t * 0.6, -t * 0.25));
                float wave2 = fbm(flowUv * 1.8 - vec2(t * 0.45, t * 0.35) + wave1 * 1.6);

                // 垂直极光光柱射线纹理（贯穿天顶到地平线）
                float curtainCoord = azimuth * 14.0 + wave1 * 4.5 + sin(elevation * 4.0 + t) * 1.2;
                float ray1 = noise(vec2(curtainCoord, elevation * 1.2 - t * 0.8));
                float ray2 = noise(vec2(curtainCoord * 2.3 + 5.2, elevation * 2.0 + t * 1.1));
                float rays = pow(clamp(ray1 * 0.6 + ray2 * 0.45, 0.0, 1.0), 1.45);

                // 纵横交织的极光丝带幕布
                float ribbon = sin(azimuth * 5.0 + wave2 * 6.5 + elevation * 3.5) * 0.5 + 0.5;
                ribbon = smoothstep(0.15, 0.92, ribbon);

                // 纯粹蓝紫色系光谱分层融合：深邃宝蓝 -> 电光蓝 -> 靛蓝紫 -> 霓虹紫罗兰 -> 幻彩紫
                vec3 baseBg = mix(uColorDeepBlue * 0.42, uColorIndigo * 0.55, smoothstep(-0.8, 0.8, elevation));
                vec3 midAurora = mix(uColorElectricBlue, uColorNeonViolet, clamp(wave2 * 1.25, 0.0, 1.0));
                vec3 highAurora = mix(uColorIndigo, uColorFantasyPurple, clamp(rays * 1.2 + ribbon * 0.35, 0.0, 1.0));

                vec3 color = mix(baseBg, midAurora, 0.52 + ribbon * 0.32);
                color = mix(color, highAurora, rays * 0.68);

                // 顶部与地平线星云光晕提亮，确保全屏无黑色死角
                float horizonGlow = exp(-abs(elevation + 0.05) * 2.2);
                color += mix(uColorElectricBlue, uColorFantasyPurple, wave1) * horizonGlow * 0.28;

                float energyBoost = 1.0 + uSurge * 0.75;
                // 当强度滑块调至 0 时平滑过渡到深蓝紫暗夜底色，默认 115% 呈现饱满全景极光
                vec3 darkFallback = vec3(0.03, 0.015, 0.08);
                vec3 finalColor = mix(darkFallback, color * energyBoost, clamp(uIntensity, 0.0, 2.0));

                gl_FragColor = vec4(finalColor, 1.0);
            }
        `;

        // 多层次大尺度环形极光帷幕着色器（增强纵深飘动立体感）
        const curtainVertexShader = `
            uniform float uTime;
            uniform float uSurge;
            varying vec2 vUv;
            varying float vWave;

            void main() {
                vUv = uv;
                vec3 pos = position;

                float speed = 0.55 + uSurge * 0.95;
                float angle = uv.x * 6.2831853;
                float wave1 = sin(angle * 4.0 + uTime * speed) * 4.5;
                float wave2 = cos(angle * 7.0 - uTime * speed * 0.75 + uv.y * 2.5) * 2.6;
                float wave3 = sin(angle * 13.0 + uTime * speed * 1.3) * 1.2;

                // 径向法线方向产生丝绸褶皱起伏
                vec3 radialDir = normalize(vec3(pos.x, 0.0, pos.z));
                pos += radialDir * (wave1 + wave2 + wave3);
                pos.y += sin(angle * 5.0 + uTime * 0.45) * 2.2;

                vWave = wave1 * 0.12 + wave2 * 0.2;
                gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
            }
        `;

        const curtainFragmentShader = `
            uniform float uTime;
            uniform float uIntensity;
            uniform float uSurge;
            uniform vec3 uColorDeepBlue;
            uniform vec3 uColorElectricBlue;
            uniform vec3 uColorIndigo;
            uniform vec3 uColorNeonViolet;
            uniform vec3 uColorFantasyPurple;

            varying vec2 vUv;
            varying float vWave;

            float hash(float n) { return fract(sin(n) * 43758.5453123); }
            float noise1D(float x) {
                float i = floor(x);
                float f = fract(x);
                float u = f * f * (3.0 - 2.0 * f);
                return mix(hash(i), hash(i + 1.0), u);
            }

            void main() {
                if (uIntensity <= 0.01) discard;

                float speed = 0.75 + uSurge * 1.45;
                // 首尾无缝衔接的环形坐标
                float loopCoord = vUv.x * 48.0 + sin(vUv.x * 12.56637 + uTime * 0.35) * 2.2;
                float ray1 = noise1D(loopCoord + uTime * speed);
                float ray2 = noise1D(loopCoord * 2.1 - uTime * speed * 1.25 + 9.4);
                float ray3 = sin(vUv.x * 125.6637 + uTime * speed * 2.0 + vWave * 3.5) * 0.5 + 0.5;
                float rays = pow(ray1 * 0.52 + ray2 * 0.33 + ray3 * 0.22, 1.5);

                // 上下柔和羽化，铺满大范围天空高度
                float bottomFade = smoothstep(0.0, 0.18, vUv.y);
                float topFade = pow(1.0 - smoothstep(0.25, 1.0, vUv.y), 1.25);
                float verticalMask = bottomFade * topFade;

                // 蓝紫色渐变流光：宝蓝/电光蓝基底 -> 靛蓝紫过渡 -> 霓虹紫罗兰/幻彩紫高光光柱
                float shift = sin(vUv.x * 12.56637 - uTime * 0.5 + vWave) * 0.5 + 0.5;
                vec3 blueTone = mix(uColorDeepBlue, uColorElectricBlue, shift);
                vec3 purpleTone = mix(uColorIndigo, uColorNeonViolet, rays);
                vec3 col = mix(blueTone, purpleTone, 0.45 + shift * 0.45);
                col = mix(col, uColorFantasyPurple, smoothstep(0.52, 0.92, rays) * 0.72);

                float energyBoost = 1.0 + uSurge * 0.85;
                float alpha = verticalMask * (0.28 + rays * 0.85) * uIntensity * energyBoost * 0.48;

                gl_FragColor = vec4(col * (1.1 + rays * 0.75) * energyBoost, clamp(alpha, 0.0, 0.9));
            }
        `;

        const auroraGroup = new THREE.Group();
        scene.add(auroraGroup);

        function initCyberAurora() {
            // 1. 全包围 360° 球形天空穹顶（无缝覆盖整个背景，彻底消除黑色背景）
            const skyGeo = new THREE.SphereGeometry(125, 64, 48);
            const skyMat = new THREE.ShaderMaterial({
                uniforms: auroraUniforms,
                vertexShader: skyDomeVertexShader,
                fragmentShader: skyDomeFragmentShader,
                side: THREE.BackSide,
                depthWrite: false
            });
            const skyDomeMesh = new THREE.Mesh(skyGeo, skyMat);
            auroraGroup.add(skyDomeMesh);

            // 2. 多层次 360° 环绕立体极光帷幕（在全视野内形成层叠飘动的蓝紫光柱）
            const curtainMaterial = new THREE.ShaderMaterial({
                uniforms: auroraUniforms,
                vertexShader: curtainVertexShader,
                fragmentShader: curtainFragmentShader,
                transparent: true,
                depthWrite: false,
                side: THREE.DoubleSide,
                blending: THREE.AdditiveBlending
            });

            const ringConfigs = [
                { radius: 52, height: 68, y: 4, rotY: 0.0 },
                { radius: 74, height: 86, y: 8, rotY: 1.1 },
                { radius: 95, height: 105, y: 2, rotY: 2.3 }
            ];

            ringConfigs.forEach((cfg) => {
                // 使用开放式圆柱环面构建 360° 无缝环绕极光幕布
                const cylGeo = new THREE.CylinderGeometry(cfg.radius, cfg.radius * 1.06, cfg.height, 180, 24, true);
                const ringMesh = new THREE.Mesh(cylGeo, curtainMaterial);
                ringMesh.position.y = cfg.y;
                ringMesh.rotation.y = cfg.rotY;
                auroraGroup.add(ringMesh);
            });
        }

        // 应用光谱配色主题
        function applyColorTheme(themeKey) {
            STATE.currentTheme = themeKey;
            const theme = CONFIG.themes[themeKey];
            scene.fog.color.setHex(theme.bgFog);

            // 更新树体粒子颜色
            const treeColors = treeGeometry.attributes.color.array;
            for (let i = 0; i < CONFIG.treeParticleCount; i++) {
                const i3 = i * 3;
                const r = treeColorRatios[i];
                let c;
                if (r < 0.45) c = theme.primary;
                else if (r < 0.75) c = theme.secondary;
                else if (r < 0.90) c = theme.deep;
                else c = theme.highlight; // 10% 星芒高光白/粉紫

                treeColors[i3] = c.r;
                treeColors[i3 + 1] = c.g;
                treeColors[i3 + 2] = c.b;
            }
            treeGeometry.attributes.color.needsUpdate = true;

            // 更新螺旋光带颜色
            const ribbonColors = ribbonGeometry.attributes.color.array;
            for (let i = 0; i < CONFIG.ribbonParticleCount; i++) {
                const i3 = i * 3;
                const c = (i % 2 === 0) ? theme.accent : theme.highlight;
                ribbonColors[i3] = c.r;
                ribbonColors[i3 + 1] = c.g;
                ribbonColors[i3 + 2] = c.b;
            }
            ribbonGeometry.attributes.color.needsUpdate = true;

            // 更新背景星辰颜色
            const dustColors = starDustGeometry.attributes.color.array;
            for (let i = 0; i < CONFIG.starDustCount; i++) {
                const i3 = i * 3;
                const c = (i % 3 === 0) ? theme.highlight : theme.secondary;
                dustColors[i3] = c.r;
                dustColors[i3 + 1] = c.g;
                dustColors[i3 + 2] = c.b;
            }
            starDustGeometry.attributes.color.needsUpdate = true;

            // 更新树顶星辰颜色
            starCoreMesh.material.color.copy(theme.highlight);
            starOuterMesh.material.color.copy(theme.accent);
            starHaloRing1.material.color.copy(theme.secondary);
            starHaloRing2.material.color.copy(theme.primary);
        }

        // 初始化所有 3D 元素
        initTreeParticles();
        initSpiralRibbon();
        initTreeTopper();
        initBaseHologram();
        initStarDustBackground();
        initCyberAurora();
        applyColorTheme('cyberPurple');

        /**
         * ============================================================================
         * 4. MEDIAPIPE HANDS 实时摄像头手势追踪引擎
         * ============================================================================
         */
        const videoElement = document.getElementById('input-video');
        const handCanvas = document.getElementById('hand-canvas');
        const handCtx = handCanvas.getContext('2d');
        const camPlaceholder = document.getElementById('cam-placeholder');
        const camLed = document.getElementById('cam-led');
        const cameraToggleBtn = document.getElementById('camera-toggle-btn');
        const gestureStatusText = document.getElementById('gesture-status-text');

        let handsInstance = null;
        let cameraUtilsInstance = null;

        // 计算两点间 2D 欧氏距离
        function dist2D(p1, p2) {
            return Math.hypot(p1.x - p2.x, p1.y - p2.y);
        }

        // 绘制赛博紫色手部骨骼关键点
        const HAND_CONNECTIONS = [
            [0,1],[1,2],[2,3],[3,4],       // 拇指
            [0,5],[5,6],[6,7],[7,8],       // 食指
            [5,9],[9,10],[10,11],[11,12],  // 中指
            [9,13],[13,14],[14,15],[15,16],// 无名指
            [13,17],[0,17],[17,18],[18,19],[19,20] // 小指与掌缘
        ];

        function drawCyberHandSkeleton(landmarks) {
            handCanvas.width = videoElement.videoWidth || 320;
            handCanvas.height = videoElement.videoHeight || 240;
            handCtx.clearRect(0, 0, handCanvas.width, handCanvas.height);

            // 绘制半透明暗紫摄像头画面底图
            handCtx.save();
            handCtx.globalAlpha = 0.55;
            handCtx.drawImage(videoElement, 0, 0, handCanvas.width, handCanvas.height);
            handCtx.restore();

            if (!landmarks) return;

            // 绘制霓虹紫色骨骼连线
            handCtx.strokeStyle = '#d946ef';
            handCtx.lineWidth = 2.5;
            handCtx.shadowColor = '#a855f7';
            handCtx.shadowBlur = 8;

            HAND_CONNECTIONS.forEach(([i, j]) => {
                const p1 = landmarks[i];
                const p2 = landmarks[j];
                handCtx.beginPath();
                handCtx.moveTo(p1.x * handCanvas.width, p1.y * handCanvas.height);
                handCtx.lineTo(p2.x * handCanvas.width, p2.y * handCanvas.height);
                handCtx.stroke();
            });

            // 绘制高光关键点节点
            landmarks.forEach((pt, idx) => {
                handCtx.beginPath();
                handCtx.arc(pt.x * handCanvas.width, pt.y * handCanvas.height, idx % 4 === 0 ? 4 : 2.5, 0, Math.PI * 2);
                handCtx.fillStyle = idx % 4 === 0 ? '#f3e8ff' : '#c084fc';
                handCtx.fill();
            });
        }

        // 解析手势语义并映射到 3D 圣诞树参数
        function processHandGestures(landmarks) {
            const wrist = landmarks[0];
            const thumbTip = landmarks[4];
            const indexTip = landmarks[8];
            const middleMcp = landmarks[9];
            const middleTip = landmarks[12];
            const ringTip = landmarks[16];
            const pinkyTip = landmarks[20];

            // 手掌参考尺寸（手腕到中指根部距离，用于归一化不同远近距离）
            const palmSize = Math.max(dist2D(wrist, middleMcp), 0.05);

            // 1. 计算五指平均伸展度（判断张开手掌 vs 握拳）
            const tips = [thumbTip, indexTip, middleTip, ringTip, pinkyTip];
            let avgTipDist = 0;
            tips.forEach(tip => {
                avgTipDist += dist2D(tip, wrist) / palmSize;
            });
            avgTipDist /= 5.0;

            // 2. 计算双指捏合距离（食指指尖与拇指指尖）
            const pinchRatio = dist2D(thumbTip, indexTip) / palmSize;

            // 3. 手掌中心位置（镜像 X 坐标，左移向左转，右移向右转）
            const palmCenterX = 1.0 - middleMcp.x; // 0(左) ~ 1(右)
            const palmCenterY = middleMcp.y;       // 0(上) ~ 1(下)

            // 映射水平与垂直旋转控制
            STATE.targetManualRotY = (palmCenterX - 0.5) * Math.PI * 2.2;
            STATE.targetTiltX = (palmCenterY - 0.5) * 0.75;

            // 映射双指捏合缩放（pinchRatio 约 0.2 ~ 1.3 -> 缩放 0.65 ~ 1.65）
            const mappedScale = THREE.MathUtils.clamp(0.55 + pinchRatio * 0.85, 0.6, 1.75);
            STATE.targetScale = mappedScale;

            // 判断手势状态：握拳 / 张开爆发 / 常规捏合操控
            if (avgTipDist < 1.18) {
                // 握拳：高能聚拢 + 超频旋转
                STATE.targetScatter = -0.32;
                STATE.targetRotYSpeed = 1.85;
                STATE.gestureName = '✊ 握拳：高能聚拢超频';
            } else if (avgTipDist > 1.85) {
                // 五指张开：星辰爆发 / 粒子星云扩散
                const burstIntensity = THREE.MathUtils.clamp((avgTipDist - 1.8) * 1.3, 0.35, 1.0);
                STATE.targetScatter = burstIntensity;
                STATE.targetRotYSpeed = 0.25;
                STATE.gestureName = '🖐 张开手掌：星辰星云爆发';
            } else {
                // 自然手势：平滑回归圣诞树并响应双指缩放
                STATE.targetScatter = 0.0;
                STATE.targetRotYSpeed = 0.45;
                STATE.gestureName = `🤏 空间操控 · 缩放 ${(mappedScale * 100).toFixed(0)}%`;
            }

            // 同步更新 UI 滑块显示
            document.getElementById('slider-scatter').value = Math.max(0, STATE.targetScatter).toFixed(2);
            document.getElementById('val-scatter').textContent = Math.max(0, STATE.targetScatter).toFixed(2);
            gestureStatusText.textContent = STATE.gestureName;
        }

        // 启动或停止摄像头
        async function toggleCamera() {
            if (STATE.isCameraActive) {
                // 关闭摄像头
                if (cameraUtilsInstance) {
                    cameraUtilsInstance.stop();
                }
                if (videoElement.srcObject) {
                    videoElement.srcObject.getTracks().forEach(track => track.stop());
                    videoElement.srcObject = null;
                }
                STATE.isCameraActive = false;
                STATE.handDetected = false;
                STATE.targetScatter = 0.0;
                STATE.targetRotYSpeed = 0.35;
                handCtx.clearRect(0, 0, handCanvas.width, handCanvas.height);
                camPlaceholder.classList.remove('hidden');
                camLed.className = 'w-1.5 h-1.5 rounded-full bg-gray-400';
                cameraToggleBtn.textContent = '开启追踪';
                cameraToggleBtn.classList.replace('bg-rose-600/80', 'bg-fuchsia-600/80');
                gestureStatusText.textContent = '已切换为鼠标/触控模式';
                showToast('摄像头已关闭，已切换为鼠标/触控模式');
                return;
            }

            // 开启摄像头
            try {
                gestureStatusText.textContent = '正在请求摄像头权限...';
                if (!handsInstance) {
                    handsInstance = new Hands({
                        locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`
                    });
                    handsInstance.setOptions({
                        maxNumHands: 1,
                        modelComplexity: 1,
                        minDetectionConfidence: 0.65,
                        minTrackingConfidence: 0.6
                    });
                    handsInstance.onResults((results) => {
                        if (!STATE.isCameraActive) return;
                        if (results.multiHandLandmarks && results.multiHandLandmarks.length > 0) {
                            STATE.handDetected = true;
                            const landmarks = results.multiHandLandmarks[0];
                            drawCyberHandSkeleton(landmarks);
                            processHandGestures(landmarks);
                        } else {
                            STATE.handDetected = false;
                            drawCyberHandSkeleton(null);
                            STATE.targetScatter = 0.0;
                            STATE.targetRotYSpeed = 0.35;
                            gestureStatusText.textContent = '👋 请将手掌置于摄像头前';
                        }
                    });
                }

                cameraUtilsInstance = new Camera(videoElement, {
                    onFrame: async () => {
                        if (STATE.isCameraActive && handsInstance) {
                            await handsInstance.send({ image: videoElement });
                        }
                    },
                    width: 320,
                    height: 240
                });

                await cameraUtilsInstance.start();
                STATE.isCameraActive = true;
                camPlaceholder.classList.add('hidden');
                camLed.className = 'w-1.5 h-1.5 rounded-full bg-emerald-400 status-dot';
                cameraToggleBtn.textContent = '关闭追踪';
                cameraToggleBtn.classList.replace('bg-fuchsia-600/80', 'bg-rose-600/80');
                gestureStatusText.textContent = '👋 请将手掌置于摄像头前';
                showToast('摄像头手势追踪已激活');
            } catch (err) {
                console.warn('摄像头启动失败或被拒绝:', err);
                STATE.isCameraActive = false;
                camPlaceholder.classList.remove('hidden');
                gestureStatusText.textContent = '未检测到摄像头 · 鼠标模式就绪';
                showToast('未获取到摄像头权限，已无缝启用鼠标/触控模式');
            }
        }

        /**
         * ============================================================================
         * 5. 鼠标 / 触控兜底交互与 UI 控件事件绑定
         * ============================================================================
         */
        // 鼠标拖拽旋转
        container.addEventListener('mousedown', (e) => {
            STATE.isDragging = true;
            STATE.prevMouseX = e.clientX;
            STATE.prevMouseY = e.clientY;
        });

        window.addEventListener('mousemove', (e) => {
            if (!STATE.isDragging) return;
            const deltaX = e.clientX - STATE.prevMouseX;
            const deltaY = e.clientY - STATE.prevMouseY;
            STATE.targetManualRotY += deltaX * 0.008;
            STATE.targetTiltX = THREE.MathUtils.clamp(STATE.targetTiltX + deltaY * 0.005, -0.5, 0.65);
            STATE.prevMouseX = e.clientX;
            STATE.prevMouseY = e.clientY;
        });

        window.addEventListener('mouseup', () => {
            STATE.isDragging = false;
        });

        // 滚轮缩放
        container.addEventListener('wheel', (e) => {
            e.preventDefault();
            STATE.targetScale = THREE.MathUtils.clamp(STATE.targetScale - e.deltaY * 0.0008, 0.5, 2.0);
        }, { passive: false });

        // 双击切换星云爆发 / 复原
        let isManualExploded = false;
        container.addEventListener('dblclick', () => {
            isManualExploded = !isManualExploded;
            STATE.targetScatter = isManualExploded ? 0.95 : 0.0;
            document.getElementById('slider-scatter').value = STATE.targetScatter;
            document.getElementById('val-scatter').textContent = STATE.targetScatter.toFixed(2);
            showToast(isManualExploded ? '✦ 触发星辰粒子星云爆发' : '✦ 圣诞树粒子形态已重构');
        });

        // 触控支持（单指旋转 + 双指缩放）
        let initialPinchDist = 0;
        let initialScale = 1.0;

        container.addEventListener('touchstart', (e) => {
            if (e.touches.length === 1) {
                STATE.isDragging = true;
                STATE.prevMouseX = e.touches[0].clientX;
                STATE.prevMouseY = e.touches[0].clientY;
            } else if (e.touches.length === 2) {
                STATE.isDragging = false;
                initialPinchDist = Math.hypot(
                    e.touches[0].clientX - e.touches[1].clientX,
                    e.touches[0].clientY - e.touches[1].clientY
                );
                initialScale = STATE.targetScale;
            }
        }, { passive: true });

        container.addEventListener('touchmove', (e) => {
            if (e.touches.length === 1 && STATE.isDragging) {
                const deltaX = e.touches[0].clientX - STATE.prevMouseX;
                const deltaY = e.touches[0].clientY - STATE.prevMouseY;
                STATE.targetManualRotY += deltaX * 0.01;
                STATE.targetTiltX = THREE.MathUtils.clamp(STATE.targetTiltX + deltaY * 0.006, -0.5, 0.65);
                STATE.prevMouseX = e.touches[0].clientX;
                STATE.prevMouseY = e.touches[0].clientY;
            } else if (e.touches.length === 2) {
                const currDist = Math.hypot(
                    e.touches[0].clientX - e.touches[1].clientX,
                    e.touches[0].clientY - e.touches[1].clientY
                );
                if (initialPinchDist > 0) {
                    STATE.targetScale = THREE.MathUtils.clamp(initialScale * (currDist / initialPinchDist), 0.5, 2.0);
                }
            }
        }, { passive: true });

        container.addEventListener('touchend', () => {
            STATE.isDragging = false;
        });

        // HUD 控制面板按钮与滑块交互
        cameraToggleBtn.addEventListener('click', toggleCamera);

        document.getElementById('btn-normal').addEventListener('click', () => {
            STATE.targetScatter = 0.0;
            STATE.targetRotYSpeed = 0.35;
            document.getElementById('slider-scatter').value = 0;
            document.getElementById('val-scatter').textContent = '0.00';
            showToast('恢复默认螺旋圣诞树形态');
        });

        document.getElementById('btn-explode').addEventListener('click', () => {
            STATE.targetScatter = 1.0;
            STATE.targetRotYSpeed = 0.25;
            document.getElementById('slider-scatter').value = 1.0;
            document.getElementById('val-scatter').textContent = '1.00';
            showToast('星云爆发：粒子向深空扩散');
        });

        document.getElementById('btn-implode').addEventListener('click', () => {
            STATE.targetScatter = -0.32;
            STATE.targetRotYSpeed = 1.85;
            document.getElementById('slider-scatter').value = 0;
            document.getElementById('val-scatter').textContent = '0.00';
            showToast('高能聚拢：核心引力超频旋转');
        });

        // 滑块事件
        document.getElementById('slider-bloom').addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            bloomPass.strength = val;
            document.getElementById('val-bloom').textContent = val.toFixed(2);
        });

        document.getElementById('slider-aurora').addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            STATE.auroraIntensity = val;
            auroraUniforms.uIntensity.value = val;
            document.getElementById('val-aurora').textContent = Math.round(val * 100) + '%';
        });

        document.getElementById('slider-scatter').addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            STATE.targetScatter = val;
            document.getElementById('val-scatter').textContent = val.toFixed(2);
        });

        document.getElementById('slider-speed').addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            STATE.spinMultiplier = val;
            document.getElementById('val-speed').textContent = val.toFixed(1) + 'x';
        });

        document.getElementById('btn-reset-view').addEventListener('click', () => {
            STATE.targetScatter = 0.0;
            STATE.targetScale = 1.0;
            STATE.targetTiltX = 0.05;
            STATE.targetManualRotY = 0.0;
            STATE.targetRotYSpeed = 0.35;
            document.getElementById('slider-scatter').value = 0;
            document.getElementById('val-scatter').textContent = '0.00';
            showToast('视角与粒子形态已重置');
        });

        // 配色方案切换
        document.querySelectorAll('.theme-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.theme-btn').forEach(b => {
                    b.classList.remove('bg-purple-800/80', 'border-fuchsia-400', 'text-white');
                    b.classList.add('bg-purple-950/60', 'border-purple-500/30', 'text-purple-200');
                });
                btn.classList.remove('bg-purple-950/60', 'border-purple-500/30', 'text-purple-200');
                btn.classList.add('bg-purple-800/80', 'border-fuchsia-400', 'text-white');
                applyColorTheme(btn.dataset.theme);
            });
        });

        // 面板折叠/展开控制
        const hudPanel = document.getElementById('hud-panel');
        document.getElementById('toggle-hud-btn').addEventListener('click', () => {
            hudPanel.classList.toggle('opacity-0');
            hudPanel.classList.toggle('pointer-events-none');
        });

        document.getElementById('close-guide-btn').addEventListener('click', () => {
            document.getElementById('guide-panel').style.display = 'none';
        });

        const camPreviewBox = document.getElementById('camera-preview-box');
        let isCamMinimized = false;
        document.getElementById('minimize-cam-btn').addEventListener('click', () => {
            isCamMinimized = !isCamMinimized;
            camPreviewBox.style.height = isCamMinimized ? '28px' : '';
        });

        // 窗口自适应
        window.addEventListener('resize', () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
            composer.setSize(window.innerWidth, window.innerHeight);
        });

        /**
         * ============================================================================
         * 6. 主动画循环（粒子插值变形、脉冲光晕与后期渲染）
         * ============================================================================
         */
        const clock = new THREE.Clock();
        let autoRotationY = 0;

        function animate() {
            requestAnimationFrame(animate);

            const dt = Math.min(clock.getDelta(), 0.05);
            const elapsed = clock.getElapsedTime();

            // 1. 阻尼平滑插值各控制状态
            STATE.currentScatter += (STATE.targetScatter - STATE.currentScatter) * 0.08;
            STATE.currentScale += (STATE.targetScale - STATE.currentScale) * 0.1;
            STATE.currentRotYSpeed += (STATE.targetRotYSpeed - STATE.currentRotYSpeed) * 0.06;
            STATE.currentTiltX += (STATE.targetTiltX - STATE.currentTiltX) * 0.08;
            STATE.currentManualRotY += (STATE.targetManualRotY - STATE.currentManualRotY) * 0.08;

            // 2. 更新圣诞树整体变换
            autoRotationY += STATE.currentRotYSpeed * STATE.spinMultiplier * dt;
            treeGroup.rotation.y = autoRotationY + STATE.currentManualRotY;
            treeGroup.rotation.x = STATE.currentTiltX;
            treeGroup.scale.setScalar(STATE.currentScale);

            // 3. 动态更新圣诞树主体粒子位置（混合圣诞树态、爆发星云态与微风呼吸感）
            const tPos = treeGeometry.attributes.position.array;
            const s = STATE.currentScatter;

            for (let i = 0; i < CONFIG.treeParticleCount; i++) {
                const i3 = i * 3;
                const bx = treeBasePositions[i3];
                const by = treeBasePositions[i3 + 1];
                const bz = treeBasePositions[i3 + 2];

                const phase = treePhases[i];
                // 微弱星辰呼吸悬浮偏移
                const breathe = Math.sin(elapsed * 2.2 + phase) * 0.06;

                if (s >= 0) {
                    // 向星云爆发形态插值
                    const ex = treeExplodePositions[i3];
                    const ey = treeExplodePositions[i3 + 1];
                    const ez = treeExplodePositions[i3 + 2];

                    // 爆发时附加旋涡旋转偏移
                    const swirlAngle = s * 1.4;
                    const cosA = Math.cos(swirlAngle);
                    const sinA = Math.sin(swirlAngle);
                    const rx = ex * cosA - ez * sinA;
                    const rz = ex * sinA + ez * cosA;

                    tPos[i3] = THREE.MathUtils.lerp(bx, rx, s) + breathe;
                    tPos[i3 + 1] = THREE.MathUtils.lerp(by, ey, s) + breathe;
                    tPos[i3 + 2] = THREE.MathUtils.lerp(bz, rz, s) + breathe;
                } else {
                    // 握拳高能向心聚拢 (s < 0)
                    const factor = 1.0 + s; // 约 0.68
                    tPos[i3] = bx * factor + breathe * 0.4;
                    tPos[i3 + 1] = by * (0.85 + factor * 0.15);
                    tPos[i3 + 2] = bz * factor + breathe * 0.4;
                }
            }
            treeGeometry.attributes.position.needsUpdate = true;

            // 4. 更新螺旋能量光带粒子流
            const rPos = ribbonGeometry.attributes.position.array;
            for (let i = 0; i < CONFIG.ribbonParticleCount; i++) {
                const i3 = i * 3;
                const bx = ribbonBasePositions[i3];
                const by = ribbonBasePositions[i3 + 1];
                const bz = ribbonBasePositions[i3 + 2];

                if (s >= 0) {
                    rPos[i3] = THREE.MathUtils.lerp(bx, ribbonExplodePositions[i3], s);
                    rPos[i3 + 1] = THREE.MathUtils.lerp(by, ribbonExplodePositions[i3 + 1], s);
                    rPos[i3 + 2] = THREE.MathUtils.lerp(bz, ribbonExplodePositions[i3 + 2], s);
                } else {
                    const factor = 1.0 + s;
                    rPos[i3] = bx * factor;
                    rPos[i3 + 1] = by;
                    rPos[i3 + 2] = bz * factor;
                }
            }
            ribbonGeometry.attributes.position.needsUpdate = true;

            // 5. 树顶八芒星自转与能量脉冲呼吸
            if (starCoreMesh && starOuterMesh) {
                starCoreMesh.rotation.y += dt * 1.4;
                starOuterMesh.rotation.y -= dt * 0.9;
                starOuterMesh.rotation.z = Math.sin(elapsed * 1.8) * 0.25;
                const pulse = 1.0 + Math.sin(elapsed * 3.5) * 0.1 + Math.max(0, s) * 0.4;
                topperGroup.scale.setScalar(pulse);
            }
            if (starHaloRing1 && starHaloRing2) {
                starHaloRing1.rotation.z += dt * 1.1;
                starHaloRing2.rotation.z -= dt * 0.85;
            }

            // 6. 底部全息能量波纹动态呼吸 & 3D MERRY CHRISTMAS 环绕光带自转
            baseRings.forEach((ringObj, idx) => {
                const wave = 1.0 + Math.sin(elapsed * 2.0 - idx * 0.8) * 0.04 + Math.max(0, s) * 0.25;
                ringObj.mesh.scale.setScalar(wave);
                ringObj.mesh.rotation.z += ringObj.speed * dt;
            });

            if (holoTextRingMesh) {
                holoTextRingMesh.rotation.y -= dt * 0.42;
                const textRingScale = 1.0 + Math.max(0, s) * 0.32 + Math.min(0, s) * 0.25;
                holoTextRingMesh.scale.set(textRingScale, 1.0 + Math.abs(s) * 0.18, textRingScale);
                holoTextRingMesh.position.y = 0.85 + Math.sin(elapsed * 2.2) * 0.12;
            }

            // 7. 深空星辰微粒缓慢漂浮
            starDustPoints.rotation.y = elapsed * 0.025;
            starDustPoints.position.y = Math.sin(elapsed * 0.4) * 0.6;
            // 7.5 更新全景蓝紫极光 GLSL 着色器时间与手势能量联动（爆发或高能聚拢均增强极光）
            auroraUniforms.uTime.value = elapsed;
            const surgeFactor = Math.max(Math.max(0, s), Math.abs(Math.min(0, s)) * 2.2);
            auroraUniforms.uSurge.value += (surgeFactor - auroraUniforms.uSurge.value) * 0.08;
            auroraGroup.rotation.y = elapsed * 0.025 + STATE.currentManualRotY * 0.22;
            auroraGroup.rotation.x = STATE.currentTiltX * 0.15;

            // 7.8 顶部 MERRY CHRISTMAS 主视觉标题随手势能量同步脉冲与扩张
            const heroWrap = document.getElementById('merry-christmas-wrap');
            if (heroWrap) {
                const heroScale = 1.0 + surgeFactor * 0.11;
                const heroGlow = 1.0 + surgeFactor * 0.55;
                heroWrap.style.transform = `scale(${heroScale.toFixed(3)})`;
                heroWrap.style.filter = `brightness(${heroGlow.toFixed(2)}) drop-shadow(0 0 ${(14 + surgeFactor * 22).toFixed(1)}px rgba(217, 70, 239, 0.75))`;
            }

            // 8. 渲染后期辉光合成画面
            composer.render();
        }

        // 页面加载完成后启动渲染与自动请求摄像头
        window.onload = function () {
            animate();
            // 延迟 600ms 自动尝试开启摄像头手势追踪（若用户拒绝或无设备则自动回退鼠标模式）
            setTimeout(() => {
                toggleCamera();
            }, 600);
        };
    </script>
</body>
</html>
