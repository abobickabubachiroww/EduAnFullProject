<template>
  <q-card bordered class="full-height stat-card">
    <q-card-section class="stat-section">
      <div class="row items-start no-wrap stat-header">
        <div class="stat-title text-subtitle2 text-grey-7">
          {{ title }}
        </div>
        <q-icon :name="icon" :color="tone" size="28px" class="stat-icon" />
      </div>

      <div class="text-h4 text-weight-bold q-mt-sm" :class="`text-${tone}`">
        {{ value }}
      </div>

      <div v-if="caption" class="text-caption text-grey-6 q-mt-xs">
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
  display: flex;
  flex-direction: column;
}

.stat-header {
  min-height: 40px;
  align-items: flex-start;
}

.stat-title {
  flex: 1;
  min-width: 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;

  word-break: break-word;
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

  .stat-header {
    min-height: 36px;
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
