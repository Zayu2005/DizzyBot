<template>
  <div class="locale-switch">
    <Select v-model="locale" size="small" style="width: 140px">
      <Option key="zh-CN" label="简体中文" value="zh-CN" />
      <Option key="en-US" label="English" value="en-US" />
    </Select>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Select, Option } from 'tdesign-vue-next'

const locale = ref('zh-CN')
</script>