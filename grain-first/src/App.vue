<template>
  <div class="full-screen-3d">
    <ThreeScene />
    <DataPanel />
  </div>
</template>

<script setup lang="ts">
import ThreeScene from './components/ThreeScene.vue';
import DataPanel from './components/DataPanel.vue';
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.full-screen-3d {
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  background: #000;
}
</style>
