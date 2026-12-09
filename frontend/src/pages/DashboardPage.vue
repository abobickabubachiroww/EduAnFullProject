<template>
  <q-page padding class="q-pa-lg">
    <!-- Заголовок -->
    <div class="q-ma-sm">
      <div class="text-h5 text-weight-bold">Dashboard</div>
      <div class="text-subtitle1 text-grey-7">
        Общая статистика и ключевые показатели студентов ЦПИ-41а
      </div>
      <div class="text-subtitle1 text-grey-7">Вагнеров И.А.</div>
    </div>
    <div class="q-mr-lg">
      <searchForm @submit="loadDashboard" />
    </div>
    <div class="text-h6 text-grey-7 text-center">Распределение по зонам риска</div>

    <div class="row q-col-gutter-md q-mt-md">
      <!-- всего студентов -->
      <div class="col-0 col-md-3"></div>
      <div class="col-12 col-md-3">
        <StatusPie
          title="Статусы студентов"
          series-name="Статус"
          :values="[normal_students, risk_students, critical_students]"
          :categories="['Вне зон риска', 'Средний риск', 'Высокий риск']"
          :colors="pieColors"
        />
      </div>

      <div class="row col-12 col-md-6 q-col-gutter-md">
        <div class="col-6 col-md-3">
          <StatCard
            class="full-height"
            title="Всего студентов212"
            :value="total_students"
            icon="people"
          />
        </div>
        <div class="col-6 col-md-3">
          <StatCard
            title="Вне зон риска"
            :value="normal_students"
            tone="positive"
            icon="done_all"
          />
        </div>
        <div class="col-12 col-md-6 q-col-gutter-md"></div>
        <div class="col-6 col-md-3">
          <StatCard
            title="Средний риск"
            :value="risk_students"
            tone="warning"
            icon="warning_amber"
          />
        </div>
        <div class="col-6 col-md-3">
          <StatCard
            title="Высокий риск"
            :value="critical_students"
            tone="negative"
            icon="crisis_alert"
          />
        </div>
      </div>
    </div>
    <div>
      <div class="text-h6 text-grey-7 q-mt-xl text-center">Индикаторы учебного процесса</div>
    </div>

    <div class="row q-col-gutter-md q-mt-md">
      <div class="col-6 col-md-3">
        <StatCard title="Общий уровень стресса" :value="average_stress_index" icon="mood_bad" />
      </div>
      <div class="col-6 col-md-3">
        <StatCard title="Посещаемость" :value="average_attendance_rate" icon="corporate_fare" />
      </div>
      <div class="col-6 col-md-3">
        <StatCard title="Успеваемость" :value="average_semester_gpa" icon="grades" />
      </div>
      <div class="col-6 col-md-3">
        <StatCard
          title="Среднее время задержки заданий"
          :value="average_assignment_delay_days"
          icon="schedule"
        />
      </div>
    </div>
  </q-page>
</template>

<script setup>
import searchForm from '@/components/searchForm.vue'
import StatCard from '@/components/StatCard.vue'
import StatusPie from '@/components/StatusPie.vue'
import { computed, ref, onMounted } from 'vue'
import { colors } from 'quasar'

const API_URL = '/api'

const dashboardData = ref(null)

// Загрузка данных с учётом фильтров
async function loadDashboard(filters = {}) {
  try {
    const params = new URLSearchParams()

    if (filters.Semester && filters.Semester !== 'allS') {
      params.append('semester', filters.Semester)
    }

    if (filters.Department && filters.Department !== 'allD') {
      params.append('department', filters.Department)
    }

    if (filters.RiskStatus && filters.RiskStatus !== 'allR') {
      params.append('risk_status', filters.RiskStatus)
    }

    const response = await fetch(`${API_URL}/dashboard?${params.toString()}`)

    if (!response.ok) {
      throw new Error('Ошибка при получении данных с сервера')
    }

    dashboardData.value = await response.json()
    console.log('Данные с сервера:', dashboardData.value)
  } catch (error) {
    console.error('Ошибка загрузки Dashboard:', error)
  }
}

// 1 виджет группа
const total_students = computed(() => dashboardData.value?.total_students ?? 0)
const normal_students = computed(() => dashboardData.value?.normal_students ?? 0)
const risk_students = computed(() => dashboardData.value?.risk_students ?? 0)
const critical_students = computed(() => dashboardData.value?.critical_students ?? 0)

// 2 виджет группа
const average_stress_index = computed(
  () => dashboardData.value?.indicators.average_stress_index.toFixed(1) ?? 0,
)
const average_attendance_rate = computed(
  () => dashboardData.value?.indicators.average_attendance_rate.toFixed(1) ?? 0,
)
const average_semester_gpa = computed(
  () => dashboardData.value?.indicators.average_semester_gpa.toFixed(1) ?? 0,
)
const average_assignment_delay_days = computed(
  () => dashboardData.value?.indicators.average_assignment_delay_days.toFixed(1) ?? 0,
)

const pieColors = computed(() => [
  colors.getPaletteColor('positive'),
  colors.getPaletteColor('warning'),
  colors.getPaletteColor('negative'),
])

// Первоначальная загрузка на все курсы и программы
onMounted(() => {
  loadDashboard()
})
</script>
