<template>
  <q-page padding class="q-pa-lg">
    <!-- Заголовок -->
    <div class="q-ma-sm">
      <div class="text-h5 text-weight-bold">Студенты</div>
      <div class="text-subtitle1 text-grey-7">Общая статистика и ключевые показатели студентов</div>
    </div>

    <div class="q-mr-lg">
      <searchForm show-risk-status @submit="loadStudents" />
    </div>

    <div v-if="loading" class="flex flex-center q-pa-xl">
      <q-spinner color="primary" size="40px" />
    </div>

    <q-banner v-else-if="error" class="bg-red-1 text-negative q-mt-md" rounded>
      {{ error }}
    </q-banner>

    <!-- Карточки студентов -->
    <template v-else>
      <div class="text-subtitle1 text-grey-7 q-mt-lg q-mb-md">
        Найдено студентов: {{ studentsData.length }}
      </div>

      <div v-if="studentsData.length" class="row q-col-gutter-md">
        <div
          v-for="student in studentsData"
          :key="student.Student_ID"
          class="col-12 col-sm-6 col-lg-4"
        >
          <StudentCard :student="student" />
        </div>
      </div>

      <div v-else class="text-center text-grey-7 q-pa-xl">Студенты не найдены</div>
    </template>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import searchForm from '@/components/searchForm.vue'
import StudentCard from '@/components/StudentCard.vue'

const API_URL = 'http://127.0.0.1:8000'

const studentsData = ref([])
const loading = ref(false)
const error = ref(null)

// Загрузка студентов с учётом фильтров
async function loadStudents(filters = {}) {
  loading.value = true
  error.value = null

  try {
    const params = new URLSearchParams()

    if (filters.Semester && filters.Semester !== 'allS') {
      params.append('semester', filters.Semester)
    }

    if (filters.Department && filters.Department !== 'allD') {
      params.append('department', filters.Department)
    }

    if (filters.RiskStatus && filters.RiskStatus !== 'allR') {
      params.append('zone', filters.RiskStatus)
    }

    const response = await fetch(`${API_URL}/students?${params.toString()}`)

    if (!response.ok) {
      throw new Error('Ошибка при получении данных с сервера')
    }

    const data = await response.json()

    studentsData.value = data.students

    console.log('Данные с сервера:', studentsData.value)
  } catch (err) {
    error.value = err.message
    console.error('Ошибка загрузки Students:', err)
  } finally {
    loading.value = false
  }
}

// Первоначальная загрузка
onMounted(() => {
  loadStudents()
})
</script>
