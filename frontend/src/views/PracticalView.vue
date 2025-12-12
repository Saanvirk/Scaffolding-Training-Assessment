<template>
  <div class="page">
    <h2>Practical – Mock Scoring</h2>
    <p>This is a placeholder: click the button to send a fake scaffold and see the scoring.</p>
    <button @click="testScore">Test CIC Practical Score</button>

    <div v-if="result">
      <p>Total: {{ result.total }}/100</p>
      <p>Competent: {{ result.competent ? 'Yes' : 'No' }}</p>
      <ul>
        <li v-for="v in result.violations" :key="v">{{ v }}</li>
      </ul>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useTrainerStore } from '../stores/trainer'

const store = useTrainerStore()
const result = ref<any | null>(null)

const testScore = async () => {
  const components = {
    standard_1: { deviation: 10, vertical_dev: 10 },
    guardrail_1: { deviation: 5, vertical_dev: 5, height: 1.0 },
  }
  result.value = await store.scorePractical(components)
}
</script>

<style scoped>
.page {
  max-width: 640px;
  margin: 2rem auto;
}
</style>
