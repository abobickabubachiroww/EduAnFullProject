<template>
  <q-card flat bordered>
    <q-card-section>
      <div class="text-h6 text-weight-bold">Учебные показатели студента</div>
    </q-card-section>

    <q-separator />

    <q-card-section>
      <q-form @submit.prevent="onSubmit" class="q-gutter-md">
        <div class="row q-col-gutter-md q-mx-md">
          <div class="col-12 col-sm-6">
            <q-input
              outlined
              dense
              type="number"
              v-model.number="form.Age"
              label="Возраст"
              hint="Целое число, например, 20"
              :rules="[
                (val) => (val !== null && val !== '') || 'Введите возраст',
                (val) =>
                  (Number.isInteger(val) && val >= 17 && val <= 30) || 'Целое число от 17 до 30',
              ]"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-select
              outlined
              dense
              v-model="form.Gender"
              :options="genderOptions"
              label="Пол"
              emit-value
              map-options
              :rules="[(val) => !!val || 'Выберите пол']"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-select
              outlined
              dense
              v-model="form.Internet_Access"
              :options="yesNoOptions"
              label="Доступ к интернету"
              emit-value
              map-options
              :rules="[(val) => (val !== null && val !== undefined) || 'Выберите значение']"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-input
              outlined
              dense
              type="number"
              step="0.1"
              v-model.number="form.Study_Hours_per_Day"
              label="Учебных часов в день"
              hint="Число от 0 до 12, допускаются дробные (4.5)"
              :rules="[
                (val) => (val !== null && val !== '') || 'Введите значение',
                (val) => (val >= 0 && val <= 12) || 'Допустимо от 0 до 12',
              ]"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-input
              outlined
              dense
              type="number"
              v-model.number="form.Attendance_Rate"
              label="Посещаемость"
              suffix="%"
              hint="Процент посещаемости, 0–100"
              :rules="[
                (val) => (val !== null && val !== '') || 'Введите значение',
                (val) => (val >= 0 && val <= 100) || 'Допустимо от 0 до 100',
              ]"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-input
              outlined
              dense
              type="number"
              v-model.number="form.Assignment_Delay_Days"
              label="Задержка сдачи заданий"
              suffix="дн."
              hint="Средняя задержка в днях, >= 0"
              :rules="[
                (val) => (val !== null && val !== '') || 'Введите значение',
                (val) => val >= 0 || 'Значение не может быть отрицательным',
              ]"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-input
              outlined
              dense
              type="number"
              v-model.number="form.Travel_Time_Minutes"
              label="Время в пути"
              suffix="мин"
              hint="Ежедневная дорога туда/обратно, >= 0"
              :rules="[
                (val) => (val !== null && val !== '') || 'Введите значение',
                (val) => val >= 0 || 'Значение не может быть отрицательным',
              ]"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-select
              outlined
              dense
              v-model="form.Part_Time_Job"
              :options="yesNoOptions"
              label="Подработка"
              emit-value
              map-options
              :rules="[(val) => (val !== null && val !== undefined) || 'Выберите значение']"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-select
              outlined
              dense
              v-model="form.Scholarship"
              :options="yesNoOptions"
              label="Стипендия"
              emit-value
              map-options
              :rules="[(val) => (val !== null && val !== undefined) || 'Выберите значение']"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-input
              outlined
              dense
              type="number"
              v-model.number="form.Stress_Index"
              label="Уровень стресса (1–10)"
              hint="Целое число от 1 до 10"
              :rules="[
                (val) => (val !== null && val !== '') || 'Введите значение',
                (val) =>
                  (Number.isInteger(val) && val >= 1 && val <= 10) || 'Целое число от 1 до 10',
              ]"
            />
          </div>

          <div class="col-12 col-sm-6">
            <q-input
              outlined
              dense
              type="number"
              step="0.01"
              v-model.number="form.Semester_GPA"
              label="GPA за текущий семестр"
              hint="Средний балл за текущий семестр, 0.0–5.0"
              :rules="[
                (val) => (val !== null && val !== '') || 'Введите значение',
                (val) => (val >= 0 && val <= 5) || 'Допустимо от 0.0 до 5.0',
              ]"
            />
          </div>

          <!-- CGPA -->
          <div class="col-12 col-sm-6">
            <q-input
              outlined
              dense
              type="number"
              step="0.01"
              v-model.number="form.CGPA"
              label="Кумулятивный GPA (CGPA)"
              hint="Средний балл за всё время обучения, 0.0–5.0"
              :rules="[
                (val) => (val !== null && val !== '') || 'Введите значение',
                (val) => (val >= 0 && val <= 5) || 'Допустимо от 0.0 до 5.0',
              ]"
            />
          </div>
        </div>

        <q-separator />

        <div class="row justify-end q-gutter-sm">
          <q-btn label="Рассчитать прогноз" color="primary" icon="psychology" type="submit" />
        </div>
      </q-form>
    </q-card-section>
  </q-card>
</template>

<script setup>
import { reactive } from 'vue'

const emit = defineEmits(['submit'])

const defaults = {
  Age: 22,
  Gender: 'male',
  Internet_Access: true,
  Study_Hours_per_Day: 3.36,
  Attendance_Rate: 86.1,
  Assignment_Delay_Days: 2,
  Travel_Time_Minutes: 20.4,
  Part_Time_Job: true,
  Scholarship: false,
  Stress_Index: 6,
  Semester_GPA: 0.96,
  CGPA: 0.9,
}

const form = reactive({ ...defaults })

const genderOptions = [
  { label: 'Мужчина', value: 'male' },
  { label: 'Женщина', value: 'female' },
]

const yesNoOptions = [
  { label: 'Да', value: true },
  { label: 'Нет', value: false },
]

function onSubmit() {
  emit('submit', { ...form })
}
</script>
