

<template>
  <div class="live2d-container">
    <canvas class="live2d-home-canvas" ref="liveCanvas" @click="handleCanvasClick"/>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from "vue";
import * as PIXI from "pixi.js";
// @ts-ignore
import { Live2DModel } from "pixi-live2d-display/cubism4";
(window as any).PIXI = PIXI;

// 定义emit事件
const emit = defineEmits(['live2d-click']);

let app: PIXI.Application;
let model: any;
let autoPlayTimer: ReturnType<typeof setInterval> | null = null;

const liveCanvas = ref();
const currentExpressionIndex = ref(0);

// 表情列表
const expressions = ['默认', '开心', '忧伤', '吐舌'];

onMounted(async () => {
  try {
    console.log('Live2D Component Mounted');
    console.log('Canvas element:', liveCanvas.value);

    if (!liveCanvas.value) {
      throw new Error('Canvas element not found');
    }

    console.log('Initializing PIXI Application...');

    // 使用现代的API，用 canvas 参数替代弃用的 view
    app = new PIXI.Application({
      canvas: liveCanvas.value,
      width: 500,
      height: 500,
      backgroundAlpha: 0,
    });

    console.log('PIXI Application initialized successfully', app);
    console.log('Canvas size:', app.canvas.width, 'x', app.canvas.height);
    console.log('Loading Live2D model from: ./haru_greeter_pro_jp/runtime/haru_greeter_t05.model3.json');

    // model = await Live2DModel.from("./gougou_vts/狗狗.model3.json");
    // model = await Live2DModel.from("./jingying1.0/jingying.model3.json");
    // model = await Live2DModel.from("./mark_free_zh/runtime/mark_free_t04.model3.json")
    //public\haru_greeter_pro_jp\runtime\haru_greeter_t05.model3.json
    model = await Live2DModel.from("./haru_greeter_pro_jp/runtime/haru_greeter_t05.model3.json");
    console.log('Live2D model loaded successfully:', model);
    console.log('Model bounds:', model.getLocalBounds());

    // model = await Live2DModel.from("./koharu_haruto/偙偼傞/runtime/koharu.model3.json")
    app.stage.addChild(model);

    // 设置模型的缩放和位置
    model.scale.set(0.15);
    model.position.set(250, 250);

    console.log('Model added to stage and positioned');
    console.log('Model scale:', model.scale.x, model.scale.y);
    console.log('Model position:', model.position.x, model.position.y);

    // 模型加载完成后自动开始循环播放
    startAutoPlay();
    console.log('Auto play started');
  } catch (error) {
    console.error('Live2D model loading or initialization failed:', error);
    if (error instanceof Error) {
      console.error('Error message:', error.message);
      console.error('Error stack:', error.stack);
    }
  }
});

onBeforeUnmount(() => {
  // 清理定时器
  if (autoPlayTimer) {
    clearInterval(autoPlayTimer);
  }
  model?.destroy();
  app?.destroy();
});

// 自动播放下一个表情
function playNextExpression() {
  if (!model) return;
  
  const currentExpression = expressions[currentExpressionIndex.value];
  model.expression(currentExpression);
  
  // 切换到下一个表情
  currentExpressionIndex.value = (currentExpressionIndex.value + 1) % expressions.length;
}

// 开始自动播放
function startAutoPlay() {
  // 立即播放第一个表情
  playNextExpression();
  // 每3秒切换一次表情
  autoPlayTimer = setInterval(playNextExpression, 3000);
}

// 处理canvas点击事件
function handleCanvasClick(event: MouseEvent) {
  // 发射点击事件给父组件
  emit('live2d-click', event);
}

</script>

<style scoped>
.live2d-container {
  position: fixed;
  bottom: 0;
  right: 0;
  z-index: 999;
  pointer-events: none;
}

canvas.live2d-home-canvas {
  display: block;
  pointer-events: auto;
  background: transparent;
}
</style>