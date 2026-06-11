<template>
  <v-chart :option="option" autoresize class="h-72" />
</template>

<script setup>
import { computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { PieChart } from 'echarts/charts'
import { TooltipComponent, LegendComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import { useUiStore } from '../../stores/ui'

use([CanvasRenderer, PieChart, TooltipComponent, LegendComponent])

const props = defineProps({ passed: { type: Number, default: 0 }, failed: { type: Number, default: 0 } })
const ui = useUiStore()

const option = computed(() => {
  const textColor = ui.isDark ? '#94a3b8' : '#64748b'
  return {
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { bottom: 0, textStyle: { color: textColor } },
    series: [{
      type: 'pie', radius: ['55%', '78%'], center: ['50%', '45%'], avoidLabelOverlap: false,
      label: { show: true, position: 'center', formatter: () => {
        const total = props.passed + props.failed
        return total ? `${Math.round(props.passed / total * 100)}%\nPass` : '—'
      }, fontSize: 20, fontWeight: 'bold', color: ui.isDark ? '#fff' : '#1e293b' },
      data: [
        { value: props.passed, name: 'Passed', itemStyle: { color: '#10b981' } },
        { value: props.failed, name: 'Failed', itemStyle: { color: '#ef4444' } },
      ],
    }],
  }
})
</script>
