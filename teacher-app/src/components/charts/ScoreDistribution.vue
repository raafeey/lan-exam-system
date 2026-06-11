<template>
  <v-chart :option="option" autoresize class="h-72" />
</template>

<script setup>
import { computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, TitleComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import { useUiStore } from '../../stores/ui'

use([CanvasRenderer, BarChart, GridComponent, TooltipComponent, TitleComponent])

const props = defineProps({ scores: { type: Array, default: () => [] }, maxScore: { type: Number, default: 100 } })
const ui = useUiStore()

const option = computed(() => {
  const buckets = [0, 0, 0, 0, 0]
  const labels = ['0-20%', '21-40%', '41-60%', '61-80%', '81-100%']
  props.scores.forEach(s => {
    const pct = props.maxScore ? (s / props.maxScore) * 100 : 0
    if (pct <= 20) buckets[0]++
    else if (pct <= 40) buckets[1]++
    else if (pct <= 60) buckets[2]++
    else if (pct <= 80) buckets[3]++
    else buckets[4]++
  })
  const textColor = ui.isDark ? '#94a3b8' : '#64748b'
  return {
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    xAxis: { type: 'category', data: labels, axisLabel: { color: textColor }, axisLine: { lineStyle: { color: textColor } } },
    yAxis: { type: 'value', axisLabel: { color: textColor }, splitLine: { lineStyle: { color: ui.isDark ? '#1e293b' : '#f1f5f9' } } },
    series: [{
      type: 'bar', data: buckets, barWidth: '50%',
      itemStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: '#818cf8' }, { offset: 1, color: '#6366f1' }] }, borderRadius: [8, 8, 0, 0] },
    }],
  }
})
</script>
