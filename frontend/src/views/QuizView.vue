<template>
  <div class="page" v-if="loaded">
    <h2>Quiz – {{ competencyLabel }}</h2>

    <form @submit.prevent="onSubmit">
      <div v-for="(q, index) in quizzes" :key="q.id" class="question">
        <p><strong>{{ index + 1 }}. {{ q.question }}</strong></p>
        <div v-for="(opt, oi) in q.options" :key="oi">
          <label>
            <input
              type="radio"
              :name="'q' + index"
              :value="oi"
              :checked="answers[index] === oi"
              @change="onSelect(index, oi)"
            />
            {{ opt }}
          </label>
        </div>
      </div>

      <button type="submit">Submit</button>
    </form>

    <div v-if="score !== null" class="result">
      <p>Score: {{ score }}%</p>
      <p v-if="passed">✅ Passed</p>
      <p v-else>❌ Not yet – review and retry</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import {
  quizzes as quizzesRef,
  answers as answersRef,
  score as scoreRef,
  passed as passedRef,
  loadQuiz,
  submitQuiz,
  selectAnswer,
} from '../stores/trainer'

const route = useRoute()
const competency = route.params.competency as string

const quizzes = computed(() => quizzesRef.value)
const answers = computed(() => answersRef.value)
const score = computed(() => scoreRef.value)
const passed = computed(() => passedRef.value)

const loaded = ref(false)
const competencyLabel = computed(() => competency.toUpperCase())

onMounted(async () => {
  await loadQuiz(competency)
  loaded.value = true
})

const onSelect = (qIndex: number, optIndex: number) => {
  selectAnswer(qIndex, optIndex)
}

const onSubmit = async () => {
  await submitQuiz(competency)
}
</script>

<style scoped>
.page {
  max-width: 700px;
  margin: 2rem auto;
}
.question {
  margin-bottom: 1.5rem;
}
.result {
  margin-top: 1.5rem;
  font-weight: bold;
}
</style>
