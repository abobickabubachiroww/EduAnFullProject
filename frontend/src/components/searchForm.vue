<template>
  <q-form @submit.prevent="onSubmit" class="row justify-end items-start q-gutter-md">
    <q-select
      :options="semesterOptions"
      outlined
      dense
      emit-value
      map-options
      style="width: 300px"
      v-model="form.Semester"
      label="Курс"
    />

    <q-select
      outlined
      dense
      emit-value
      map-options
      v-model="form.Department"
      :options="departmentOptions"
      label="Факультет"
      style="width: 300px"
    />

    <q-select
      v-if="showRiskStatus"
      outlined
      dense
      emit-value
      map-options
      v-model="form.RiskStatus"
      :options="riskStatusOptions"
      label="Статус риска"
      style="width: 300px"
    />

    <q-btn label="Поиск" color="primary" icon="search" type="submit" />
  </q-form>
</template>

<script setup>
import { reactive, computed, watch } from 'vue'

const props = defineProps({
  showRiskStatus: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['submit'])

const allSemesterOptions = [
  { label: 'Все курсы', value: 'allS' },
  { label: '1 курс', value: '1' },
  { label: '2 курс', value: '2' },
  { label: '3 курс', value: '3' },
  { label: '4 курс', value: '4' },
]

const allDepartmentOptions = [
  { label: 'Все факультеты', value: 'allD' },
  { label: 'Arts', value: 'Arts' },
  { label: 'Business', value: 'Business' },
  { label: 'CS', value: 'CS' },
  { label: 'Engineering', value: 'Engineering' },
  { label: 'Science', value: 'Science' },
]

const riskStatusOptions = [
  { label: 'Все статусы', value: 'allR' },
  { label: 'Вне зон риска', value: 'normal' },
  { label: 'Средний риск', value: 'risk' },
  { label: 'Высокий риск', value: 'critical' },
]

const semesterOptions = computed(() =>
  props.showRiskStatus ? allSemesterOptions.filter((o) => o.value !== 'allS') : allSemesterOptions,
)

const departmentOptions = computed(() =>
  props.showRiskStatus
    ? allDepartmentOptions.filter((o) => o.value !== 'allD')
    : allDepartmentOptions,
)

const defaults = {
  Semester: 'allS',
  Department: 'allD',
  RiskStatus: 'allR',
}

const form = reactive({ ...defaults })

watch(
  () => props.showRiskStatus,
  (withRisk) => {
    if (withRisk) {
      if (form.Semester === 'allS') {
        form.Semester = semesterOptions.value[0]?.value
      }

      if (form.Department === 'allD') {
        form.Department = departmentOptions.value[0]?.value
      }
    }
  },
  { immediate: true },
)

function onSubmit() {
  const payload = {
    Semester: form.Semester,
    Department: form.Department,
  }

  if (props.showRiskStatus) {
    payload.RiskStatus = form.RiskStatus
  }

  emit('submit', payload)
}
</script>
