<template>
  <q-card
    v-if="student"
    bordered
    class="full-height student-card"
    :style="{ borderLeft: `4px solid ${riskColor}` }"
  >
    <!-- Шапка -->
    <q-card-section class="q-pb-xs">
      <div class="row items-center justify-between no-wrap">
        <div class="column">
          <span class="text-subtitle2 text-weight-bold">
            {{ student.Student_ID }}
          </span>
          <span class="text-caption text-grey-7">
            {{ student.Department }}
          </span>
        </div>

        <div class="column items-end">
          <q-badge :color="riskTone" :label="riskLabel" />
          <span class="text-caption text-grey-7">
            {{ Number(student.risk_percent ?? 0).toFixed(1) }}%
          </span>
        </div>
      </div>
    </q-card-section>

    <q-separator />

    <!-- Ключевые метрики -->
    <q-card-section class="q-py-sm">
      <div class="metric-row">
        <span class="text-caption text-grey-7">Средний балл за время обучения</span>
        <span class="text-weight-medium" :class="gpaClass">{{ student.CGPA }}</span>
      </div>
      <div class="metric-row">
        <span class="text-caption text-grey-7">Средний балл за семестр</span>
        <span class="text-weight-medium" :class="gpaClass">{{ student.Semester_GPA }}</span>
      </div>
      <div class="metric-row">
        <span class="text-caption text-grey-7">Посещаемость</span>
        <span class="text-weight-medium" :class="attendanceClass">
          {{ student.Attendance_Rate }}%
        </span>
      </div>
      <div class="metric-row">
        <span class="text-caption text-grey-7">Стресс</span>
        <span class="text-weight-medium" :class="stressClass"> {{ student.Stress_Index }}/10 </span>
      </div>
    </q-card-section>

    <q-separator />

    <q-card-section class="q-py-sm">
      <div class="row q-gutter-xs q-mb-xs">
        <q-badge outline color="grey-7">{{ student.Semester }} семестр</q-badge>
        <q-badge outline color="grey-7">{{ student.Age }} лет</q-badge>
        <q-badge outline color="grey-7">{{ student.Gender }}</q-badge>
      </div>

      <div class="row q-gutter-xs q-mb-xs">
        <q-badge :color="student.Internet_Access ? 'positive' : 'negative'" outline>
          Интернет: {{ student.Internet_Access ? 'Да' : 'Нет' }}
        </q-badge>

        <q-badge :color="student.Scholarship ? 'positive' : 'warning'" outline>
          Стипендия: {{ student.Scholarship ? 'Да' : 'Нет' }}
        </q-badge>

        <q-badge :color="student.Part_Time_Job ? 'warning' : 'grey'" outline>
          Подработка: {{ student.Part_Time_Job ? 'Да' : 'Нет' }}
        </q-badge>
      </div>

      <div class="text-caption text-grey-7">
        Учёба {{ student.Study_Hours_per_Day }} ч/день · Дорога
        {{ student.Travel_Time_Minutes }} мин · Средние время на ДЗ
        {{ student.Assignment_Delay_Days }} дн.
      </div>
    </q-card-section>

    <q-card-actions align="right" class="q-pt-none">
      <q-btn flat dense label="Подробнее" color="primary" :to="`/students/${student.Student_ID}`" />
    </q-card-actions>
  </q-card>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  student: { type: Object, required: true },
})

const riskTone = computed(() => {
  const zone = props.student.risk_zone

  if (zone === 'critical' || zone === 'high') return 'negative'
  if (zone === 'risk' || zone === 'medium') return 'warning'

  return 'positive'
})

const riskLabel = computed(() => {
  const zone = props.student.risk_zone

  if (zone === 'critical' || zone === 'high') return 'Критическая зона'
  if (zone === 'risk' || zone === 'medium') return 'Зона риска'

  return 'Норма'
})

const riskColor = computed(() => {
  const map = {
    negative: '#c10015',
    warning: '#f2c037',
    positive: '#21ba45',
  }

  return map[riskTone.value]
})

const gpaClass = computed(() => {
  const v = Number(props.student?.CGPA) || 0
  if (v < 3) return 'text-negative'
  if (v < 3.5) return 'text-warning'
  return 'text-positive'
})

const attendanceClass = computed(() => {
  const v = Number(props.student?.Attendance_Rate) || 0
  if (v < 70) return 'text-negative'
  if (v < 85) return 'text-warning'
  return 'text-positive'
})

const stressClass = computed(() => {
  const v = Number(props.student?.Stress_Index) || 0
  if (v >= 7) return 'text-negative'
  if (v >= 5) return 'text-warning'
  return 'text-positive'
})
</script>

<style scoped>
.metric-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 2px 0;
}
.student-card {
  transition: box-shadow 0.2s;
}
.student-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}
</style>
