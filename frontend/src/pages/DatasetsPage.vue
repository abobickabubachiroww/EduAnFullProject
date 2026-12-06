<template>
  <q-page padding class="q-pa-lg">
    <div class="q-ma-sm">
      <div class="text-h5 text-weight-bold">Наборы данных</div>
      <div class="text-subtitle1 text-grey-7">Загрузка и удаление данных в системе</div>
    </div>

    <!-- Удаление студента -->
    <div class="q-pl-md q-pt-md text-subtitle2">Удаление данных</div>

    <div class="q-pa-md">
      <q-form @submit.prevent="onSubmit" class="row items-start q-gutter-md">
        <q-input
          outlined
          dense
          style="width: 300px"
          v-model.number="form.Value"
          label="ID студента"
          type="number"
          :rules="[
            (v) => (v !== null && v !== '') || 'Введите ID студента',
            (v) => (Number.isInteger(v) && v > 0) || 'ID должен быть положительным целым числом',
          ]"
          lazy-rules
        />

        <q-btn
          label="Удалить"
          color="negative"
          icon="delete"
          type="submit"
          :loading="deleteLoading"
        />
      </q-form>
    </div>

    <!-- Загрузка данных -->
    <div class="q-pl-md q-pt-md text-subtitle2">Загрузка данных</div>

    <div class="q-pa-md">
      <q-uploader
        :factory="factoryFn"
        label="Выберите CSV-файл"
        accept=".csv,text/csv"
        auto-upload
        multiple
        field-name="file"
        style="max-width: 400px"
        @uploaded="onUploadSuccess"
        @failed="onUploadFailed"
      />
    </div>

    <!-- История загрузок -->
    <div class="q-pl-md q-pt-md text-subtitle2">История загрузок</div>

    <div class="q-pa-md">
      <q-table
        flat
        bordered
        :rows="imports"
        :columns="importColumns"
        row-key="id"
        :loading="importsLoading"
        no-data-label="Нет загруженных наборов данных"
      >
        <template #body-cell-imported_at="props">
          <q-td :props="props">
            {{ formatDate(props.value) }}
          </q-td>
        </template>

        <template #body-cell-rows_inserted="props">
          <q-td :props="props">
            <span class="text-positive text-weight-medium">
              {{ props.value }}
            </span>
          </q-td>
        </template>

        <template #body-cell-rows_updated="props">
          <q-td :props="props">
            <span class="text-info text-weight-medium">
              {{ props.value }}
            </span>
          </q-td>
        </template>

        <template #top-right>
          <q-btn
            flat
            round
            icon="refresh"
            color="primary"
            :loading="importsLoading"
            @click="loadImports"
          >
            <q-tooltip>Обновить историю</q-tooltip>
          </q-btn>
        </template>
      </q-table>
    </div>
  </q-page>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useQuasar } from 'quasar'

const $q = useQuasar()

const API_URL = 'http://127.0.0.1:8000'

// Удаление студента
const deleteLoading = ref(false)

const form = reactive({
  Value: '',
})

function onSubmit() {
  if (!form.Value) return

  const value = form.Value

  $q.dialog({
    title: 'Подтвердите удаление',
    message: `Точно удалить студента с ID «${value}»? Действие необратимо.`,
    cancel: {
      label: 'Отмена',
      color: 'grey',
      flat: true,
    },
    ok: {
      label: 'Удалить',
      color: 'negative',
    },
    persistent: true,
  }).onOk(() => {
    deleteData(value)
  })
}

async function deleteData(value) {
  deleteLoading.value = true

  const payload = {
    Student_ID: String(value),
  }

  try {
    const response = await fetch(`${API_URL}/students/delete`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        accept: '*/*',
      },
      body: JSON.stringify(payload),
    })

    const data = await response.json().catch(() => null)

    if (!response.ok) {
      throw new Error(data?.detail || `Ошибка удаления: ${response.status}`)
    }

    $q.notify({
      type: 'positive',
      message: 'Студент удален',
      position: 'top-right',
      timeout: 3000,
    })

    form.Value = ''
    await loadImports()
  } catch (err) {
    $q.notify({
      type: 'negative',
      message: err.message || 'Не удалось удалить студента',
      position: 'top-right',
      timeout: 3000,
    })

    console.error('Ошибка удаления:', err)
  } finally {
    deleteLoading.value = false
  }
}

// Загрузка CSV
function factoryFn() {
  return {
    url: `${API_URL}/datasets/import`,
    method: 'POST',
    fieldName: 'file',
  }
}

function onUploadSuccess() {
  $q.notify({
    type: 'positive',
    message: 'Файл успешно загружен',
    position: 'top-right',
    timeout: 3000,
  })

  loadImports()
}

function onUploadFailed() {
  $q.notify({
    type: 'negative',
    message: 'Не удалось загрузить файл',
    position: 'top-right',
    timeout: 3000,
  })
}

// История загрузок
const imports = ref([])
const importsLoading = ref(false)

const importColumns = [
  {
    name: 'filename',
    label: 'Название файла',
    field: 'filename',
    align: 'left',
  },
  {
    name: 'imported_at',
    label: 'Дата загрузки',
    field: 'imported_at',
    align: 'left',
  },
  {
    name: 'rows_total',
    label: 'Всего строк',
    field: 'rows_total',
    align: 'center',
  },
  {
    name: 'rows_inserted',
    label: 'Добавлено',
    field: 'rows_inserted',
    align: 'center',
  },
  {
    name: 'rows_updated',
    label: 'Обновлено',
    field: 'rows_updated',
    align: 'center',
  },
]

async function loadImports() {
  importsLoading.value = true

  try {
    const response = await fetch(`${API_URL}/datasets/imports?offset=0&limit=100`)

    if (!response.ok) {
      throw new Error('Не удалось загрузить историю импорта')
    }

    const data = await response.json()
    imports.value = data.imports || []
  } catch (err) {
    $q.notify({
      type: 'negative',
      message: err.message,
      position: 'top-right',
      timeout: 3000,
    })
  } finally {
    importsLoading.value = false
  }
}

// Форматирование даты
function formatDate(value) {
  if (!value) return '—'

  return new Date(value).toLocaleString('ru-RU')
}

onMounted(() => {
  loadImports()
})
</script>
