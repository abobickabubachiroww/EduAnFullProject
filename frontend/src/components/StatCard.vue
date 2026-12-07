<template>
  <q-card bordered class="full-height stat-card">
    <q-card-section class="stat-section">
      <div class="row items-start no-wrap">
        <div class="stat-title text-subtitle2 text-grey-7">
          {{ title }}
        </div>

        <q-icon :name="icon" :color="tone" size="28px" class="stat-icon" />
      </div>

      <div class="text-h4 text-weight-bold q-mt-md" :class="`text-${tone}`">
        {{ value }}
      </div>

      <div v-if="caption" class="text-caption text-grey-6">
        {{ caption }}
      </div>
    </q-card-section>
  </q-card>
</template>

<script setup>
defineProps({
  title: { type: String, required: true },
  value: { type: [String, Number], required: true },
  caption: { type: String, default: '' },
  icon: { type: String, default: 'insights' },
  tone: { type: String, default: 'primary' },
})
</script>

<style scoped>
.stat-section {
  height: 100%;
}

.stat-title {
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
}

.stat-icon {
  flex-shrink: 0;
  margin-left: 8px;
}

@media (max-width: 600px) {
  .stat-card {
    min-height: 120px;
  }

  .stat-section {
    padding: 12px;
  }

  .stat-title {
    font-size: 12px;
    line-height: 1.4;
  }

  .stat-icon {
    font-size: 24px !important;
  }
}
</style>
