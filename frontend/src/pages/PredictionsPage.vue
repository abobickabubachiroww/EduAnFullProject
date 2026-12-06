<template>
  <q-page padding class="q-pa-lg">
    <!-- Заголовок -->
    <div class="q-ma-sm">
      <div class="text-h5 text-weight-bold">Прогнозирование</div>

      <div class="text-subtitle1 text-grey-7">
        Анализ изменения статуса риска студента путем моделирования изменения параметров.
      </div>

      <div class="text-caption text-grey-7">Данные не сохраняются в базе данных.</div>
    </div>

    <!-- Форма и результат -->
    <div class="row q-col-gutter-md q-mt-lg">
      <!-- Форма -->
      <div class="col-12 col-md-6">
        <predictPersonalForm @submit="makePrediction" />
      </div>

      <!-- Результат -->
      <div class="col-12 col-md-6">
        <q-card flat bordered class="full-height">
          <q-card-section>
            <div class="text-h6 text-weight-bold">Результат</div>

            <div class="text-caption text-grey-7">Вероятность отчисления студента</div>
          </q-card-section>

          <q-separator />

          <q-card-section>
            <!-- Загрузка -->
            <div v-if="loading" class="flex flex-center q-pa-lg">
              <q-spinner color="primary" size="40px" />
            </div>

            <!-- Ошибка -->
            <q-banner v-else-if="error" class="bg-red-1 text-negative" rounded>
              {{ error }}
            </q-banner>

            <!-- Результат прогноза -->
            <div v-else-if="predictionData">
              <!-- Вероятность -->
              <div class="text-center q-py-md">
                <div class="text-h3 text-weight-bold" :class="`text-${riskColorName}`">
                  {{ predictionData.risk_percent.toFixed(1) }}%
                </div>

                <div class="text-subtitle2 text-grey-7">Вероятность отчисления</div>
              </div>

              <!-- Индикатор вероятности -->
              <q-linear-progress
                :value="predictionData.dropout_probability"
                :color="riskColorName"
                size="12px"
                rounded
                class="q-mb-md"
              />

              <!-- Зона риска -->
              <div class="text-center">
                <q-badge :color="riskColorName" class="q-pa-sm">
                  {{ riskLabel }}
                </q-badge>
              </div>

              <!-- Предсказание -->
              <div class="text-body2 q-mt-md">
                Прогноз модели:

                <span class="text-weight-bold">
                  {{
                    predictionData.dropout_predicted
                      ? 'Отчисление вероятно'
                      : 'Отчисление не прогнозируется'
                  }}
                </span>
              </div>

              <q-separator class="q-my-lg" />

              <!-- Факторы влияния -->
              <div class="text-subtitle1 text-weight-bold q-mb-md">Основные факторы влияния</div>

              <div
                v-for="factor in predictionData.risk_factors"
                :key="factor.feature"
                class="q-mb-md"
              >
                <div class="row justify-between items-center">
                  <span>
                    {{ factorLabels[factor.feature] || factor.feature }}
                  </span>

                  <span class="text-weight-medium">
                    {{ factor.effect_pp > 0 ? '+' : '' }}{{ factor.effect_pp.toFixed(2) }} п.п.
                  </span>
                </div>

                <q-linear-progress
                  :value="Math.min(Math.abs(factor.effect_pp) / 100, 1)"
                  color="warning"
                  size="8px"
                  rounded
                  class="q-mt-xs"
                />
              </div>
            </div>

            <!-- Начальное состояние -->
            <div v-else class="text-center text-grey-6 q-pa-lg">
              Заполните форму и нажмите «Рассчитать прогноз»
            </div>
          </q-card-section>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed } from 'vue'
import predictPersonalForm from '@/components/predict/predictPersonalForm.vue'

const API_URL = 'http://127.0.0.1:8000'

const predictionData = ref(null)
const loading = ref(false)
const error = ref(null)

// Названия факторов
const factorLabels = {
  Semester_GPA: 'GPA за семестр',
  Part_Time_Job: 'Подработка',
  Stress_Index: 'Уровень стресса',
  Attendance_Rate: 'Посещаемость',
  Assignment_Delay_Days: 'Задержка заданий',
  CGPA: 'Общий GPA',
  Study_Hours_per_Day: 'Учебные часы в день',
  Travel_Time_Minutes: 'Время в пути',
  Scholarship: 'Стипендия',
  Internet_Access: 'Доступ к интернету',
  Age: 'Возраст',
  Gender: 'Пол',
}

// Название зоны риска
const riskLabel = computed(() => {
  const zones = {
    normal: 'Норма',
    risk: 'Зона риска',
    critical: 'Критическая зона',
  }

  return zones[predictionData.value?.risk_zone] || 'Норма'
})

// Цвет зоны риска из палитры Quasar
const riskColorName = computed(() => {
  const colors = {
    normal: 'positive',
    risk: 'warning',
    critical: 'negative',
  }

  return colors[predictionData.value?.risk_zone] || 'positive'
})

// Отправка запроса на сервер
async function makePrediction(form) {
  loading.value = true
  error.value = null
  predictionData.value = null

  try {
    const params = new URLSearchParams()

    params.append('Age', form.Age)
    params.append('Gender', form.Gender)
    params.append('Internet_Access', form.Internet_Access)
    params.append('Study_Hours_per_Day', form.Study_Hours_per_Day)
    params.append('Attendance_Rate', form.Attendance_Rate)
    params.append('Assignment_Delay_Days', form.Assignment_Delay_Days)
    params.append('Travel_Time_Minutes', form.Travel_Time_Minutes)
    params.append('Part_Time_Job', form.Part_Time_Job)
    params.append('Scholarship', form.Scholarship)
    params.append('Stress_Index', form.Stress_Index)
    params.append('Semester_GPA', form.Semester_GPA)
    params.append('CGPA', form.CGPA)

    const response = await fetch(`${API_URL}/predict?${params.toString()}`)

    if (!response.ok) {
      throw new Error('Не удалось получить прогноз от сервера')
    }

    predictionData.value = await response.json()

    console.log('Результат прогнозирования:', predictionData.value)
  } catch (err) {
    error.value = err.message
    console.error('Ошибка прогнозирования:', err)
  } finally {
    loading.value = false
  }
}
</script>
