<template>
  <n-space vertical>
    <!-- 总体统计 -->
    <n-card title="📊 总体统计" size="small">
      <n-statistic
        v-if="chatStore.stats"
        label="总人数"
        :value="chatStore.stats.total_count"
      />
      <n-skeleton v-else text :repeat="2" />
    </n-card>

    <!-- 等级分布 -->
    <n-card title="📈 综合评定分布" size="small">
      <div v-if="chatStore.stats" ref="levelChartRef" class="chart"></div>
      <n-skeleton v-else text :repeat="5" />
    </n-card>

    <!-- 平均分 -->
    <n-card title="🎯 各项平均分" size="small">
      <div v-if="chatStore.stats" ref="scoreChartRef" class="chart"></div>
      <n-skeleton v-else text :repeat="5" />
    </n-card>
  </n-space>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useChatStore } from '../stores/chat'

const chatStore = useChatStore()
const levelChartRef = ref<HTMLElement>()
const scoreChartRef = ref<HTMLElement>()
let levelChart: echarts.ECharts | null = null
let scoreChart: echarts.ECharts | null = null

const initLevelChart = () => {
  if (!levelChartRef.value || !chatStore.stats) return

  levelChart = echarts.init(levelChartRef.value)

  const data = chatStore.stats.level_distribution
  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}人 ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      textStyle: {
        fontSize: 10
      }
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        data: Object.entries(data).map(([name, value]) => ({
          name,
          value
        }))
      }
    ]
  }

  levelChart.setOption(option)
}

const initScoreChart = () => {
  if (!scoreChartRef.value || !chatStore.stats) return

  scoreChart = echarts.init(scoreChartRef.value)

  const data = chatStore.stats.avg_scores
  const option: echarts.EChartsOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      max: 100
    },
    yAxis: {
      type: 'category',
      data: ['综合', 'BMI', '肺活量', '50米跑', '坐位体前屈', '立定跳远', '1000米跑', '引体向上'],
      axisLabel: {
        fontSize: 10
      }
    },
    series: [
      {
        type: 'bar',
        data: [
          data.total,
          data.bmi,
          data.vital_capacity,
          data.run_50m,
          data.sit_reach,
          data.standing_jump,
          data.run_1000m,
          data.pull_up
        ],
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#83bff6' },
            { offset: 0.5, color: '#188df0' },
            { offset: 1, color: '#188df0' }
          ])
        }
      }
    ]
  }

  scoreChart.setOption(option)
}

// 监听数据变化
watch(() => chatStore.stats, async () => {
  await nextTick()
  initLevelChart()
  initScoreChart()
}, { immediate: true })

// 窗口大小变化时重新渲染
onMounted(() => {
  window.addEventListener('resize', () => {
    levelChart?.resize()
    scoreChart?.resize()
  })
})
</script>

<style scoped>
.chart {
  width: 100%;
  height: 200px;
}
</style>
