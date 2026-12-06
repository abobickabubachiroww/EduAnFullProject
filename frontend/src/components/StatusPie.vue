<template>
  <q-card bordered class="full-height">
    <div class="q-ma-sm">
      <v-chart :option="option" style="height: 400px" autoresize />
    </div>
  </q-card>
</template>

<script setup>
import { computed } from 'vue'
import { use } from 'echarts/core'
import {
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  ToolboxComponent,
} from 'echarts/components'
import { PieChart } from 'echarts/charts'
import { CanvasRenderer } from 'echarts/renderers'
import VChart from 'vue-echarts'

use([TooltipComponent, LegendComponent, TitleComponent, ToolboxComponent, PieChart, CanvasRenderer])

const props = defineProps({
  title: {
    type: String,
    required: true,
  },

  values: {
    type: Array,
    required: true,
  },

  categories: {
    type: Array,
    required: true,
  },

  colors: {
    type: Array,
    default: null,
  },

  seriesName: {
    type: String,
    default: 'Распределение',
  },
})

const option = computed(() => ({
  color: props.colors ?? undefined,
  title: { text: props.title, left: 'center', top: 10 },
  tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
  legend: { bottom: 5, left: 'center' },
  toolbox: {
    show: true,
    feature: {
      saveAsImage: {
        show: true,
        title: 'Сохранить',
        name: props.title || 'chart',
        pixelRatio: 2,
      },
    },
  },
  series: [
    {
      name: props.seriesName,
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '55%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { formatter: '{d}%' },
      data: props.categories.map((name, i) => ({
        name,
        value: props.values[i] ?? 0,
      })),
    },
  ],
}))
</script>
