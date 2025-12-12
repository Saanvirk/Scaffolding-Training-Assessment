<template>
  <div class="page">
    <h1>Metal Scaffolder Trainer – Phase 0</h1>
    <p>Select what you want to practice:</p>
    <ul>
      <li><router-link to="/quiz/standards">Written – Standards</router-link></li>
      <li><router-link to="/quiz/components">Written – Components</router-link></li>
      <li><router-link to="/quiz/stability">Written – Stability</router-link></li>
      <li><router-link to="/practical">Practical – Erection/Dismantling</router-link></li>
    </ul>
  </div>
</template>

<script setup lang="ts"></script>

<style scoped>
.page {
  max-width: 640px;
  margin: 2rem auto;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
}
</style>
