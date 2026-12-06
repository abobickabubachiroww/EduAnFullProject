<template>
  <q-card bordered class="full-height">
    <q-card-section>
      <div class="row items-start justify-between no-wrap">
        <span class="text-subtitle2 text-grey-7">{{ title }}</span>
        <q-icon :name="icon" :color="tone" size="28px" />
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
  tone: { type: String, default: 'primary' }, // positive|negative|warning|info|primary
})
</script>
