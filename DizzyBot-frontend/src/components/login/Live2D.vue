

<template>
  <canvas ref="liveCanvas" width="500" height="500"/>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from "vue";
import * as PIXI from "pixi.js";
// @ts-ignore
import { Live2DModel } from "pixi-live2d-display/cubism4";
(window as any).PIXI = PIXI;

let app: PIXI.Application;
let model: any;
let autoPlayTimer: number | null = null;

const liveCanvas = ref();


onMounted(async () => {
  app = new PIXI.Application({
    view: liveCanvas.value,
    autoStart: true,
    resizeTo: window,
    backgroundAlpha: 0,
  });

  // model = await Live2DModel.from("./gougou_vts/狗狗.model3.json");
  // model = await Live2DModel.from("./jingying1.0/jingying.model3.json");
  // model = await Live2DModel.from("./mark_free_zh/runtime/mark_free_t04.model3.json")
  //public\haru_greeter_pro_jp\runtime\haru_greeter_t05.model3.json
  model = await Live2DModel.from("./haru_greeter_pro_jp/runtime/haru_greeter_t05.model3.json")
  // model = await Live2DModel.from("./koharu_haruto/偙偼傞/runtime/koharu.model3.json")
  app.stage.addChild(model);
  model.scale.set(0.15);
});


</script>

<style scoped>
canvas {
  position: absolute;
  top: -120px;    /* 距离父容器顶部 */
  left: 8px;   /* 距离父容器左侧 */
}
</style>