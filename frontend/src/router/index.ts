import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import QuizView from '../views/QuizView.vue'
import PracticalView from '../views/PracticalView.vue'

const routes = [
  { path: '/', component: Dashboard },
  { path: '/quiz/:competency', component: QuizView, props: true },
  { path: '/practical', component: PracticalView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
