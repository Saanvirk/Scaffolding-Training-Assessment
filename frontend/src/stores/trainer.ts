import { ref, computed } from "vue"

export type Question = {
  id: string
  topic: string
  question: string
  options: string[]
  correct_index: number
  difficulty: string
  paper_index: number
}

const quizzes = ref<Question[]>([])
const score = ref<number | null>(null)
const passed = ref<boolean | null>(null)
const answers = ref<number[]>([])

const getCorrectIndices = () => quizzes.value.map((q) => q.correct_index)

const totalQuestions = computed(() => quizzes.value.length)

const allAnswered = computed(
  () =>
    answers.value.length === quizzes.value.length &&
    quizzes.value.length > 0 &&
    answers.value.every(
      (a) => a !== null && a !== undefined && Number.isInteger(a) && a >= 0,
    ),
)

const loadQuiz = async (competency: string) => {
  const res = await fetch("http://127.0.0.1:8000/generate-written-paper", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ competency }),
  })

  if (!res.ok) {
    console.error("Failed to load quiz", res.status)
    return
  }

  const data = await res.json()
  quizzes.value = data.questions
  score.value = null
  passed.value = null
  answers.value = Array.from({ length: quizzes.value.length }, () => -1)
}

const submitQuiz = async (competency: string) => {
  const correct_indices = getCorrectIndices()

  const res = await fetch(
    `http://127.0.0.1:8000/api/quiz/${competency}/submit`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        answers: answers.value,
        correct_indices,
      }),
    },
  )

  if (!res.ok) {
    console.error("Failed to submit quiz", res.status)
    return
  }

  const data = await res.json()
  score.value = data.score
  passed.value = data.passed
}

const scorePractical = async (components: Record<string, any>) => {
  const res = await fetch(
    "http://127.0.0.1:8000/api/game/practical/score",
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        components,
        time_taken: 0,
        violations: [],
      }),
    },
  )

  if (!res.ok) {
    console.error("Failed to score practical", res.status)
    return
  }

  const data = await res.json()
  console.log("Practical score", data)
}

const selectAnswer = (questionIndex: number, optionIndex: number) => {
  if (
    questionIndex < 0 ||
    questionIndex >= quizzes.value.length ||
    optionIndex < 0 ||
    optionIndex > 3
  ) {
    return
  }
  answers.value[questionIndex] = optionIndex
}

export {
  quizzes,
  answers,
  score,
  passed,
  totalQuestions,
  allAnswered,
  loadQuiz,
  submitQuiz,
  scorePractical,
  selectAnswer,
}
