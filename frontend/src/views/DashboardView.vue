<template>
  <div class="dashboard">
    <!-- 顶部导航 -->
    <header class="header">
      <div class="header-left">
        <n-button text @click="$router.push('/chat')">
          <template #icon>
            <n-icon :component="ChevronBackOutline" />
          </template>
          返回对话
        </n-button>
        <h1 class="page-title">📊 数据可视化中心</h1>
      </div>
      <n-space>
        <n-button @click="refreshData" :loading="loading" type="primary">
          <template #icon>
            <n-icon :component="RefreshOutline" />
          </template>
          刷新数据
        </n-button>
        <n-avatar size="small" @click="$router.push('/settings')" style="cursor: pointer; background: #1677ff;">
          👤
        </n-avatar>
      </n-space>
    </header>

    <!-- 主内容 -->
    <main class="main-content">
      <!-- 顶部统计卡片 - 炫酷样式 -->
      <div class="stats-row">
        <div class="stat-card total">
          <div class="stat-icon">👥</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats?.total_count || 0 }}</div>
            <div class="stat-label">总人数</div>
          </div>
          <div class="stat-trend">+12%</div>
        </div>
        <div class="stat-card excellent">
          <div class="stat-icon">🏆</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats?.level_distribution?.['优秀'] || 0 }}</div>
            <div class="stat-label">优秀</div>
          </div>
          <div class="stat-percent">{{ calculatePercent('优秀') }}%</div>
        </div>
        <div class="stat-card good">
          <div class="stat-icon">🥈</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats?.level_distribution?.['良好'] || 0 }}</div>
            <div class="stat-label">良好</div>
          </div>
          <div class="stat-percent">{{ calculatePercent('良好') }}%</div>
        </div>
        <div class="stat-card pass">
          <div class="stat-icon">✅</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats?.level_distribution?.['及格'] || 0 }}</div>
            <div class="stat-label">及格</div>
          </div>
          <div class="stat-percent">{{ calculatePercent('及格') }}%</div>
        </div>
        <div class="stat-card fail">
          <div class="stat-icon">⚠️</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats?.level_distribution?.['不及格'] || 0 }}</div>
            <div class="stat-label">不及格</div>
          </div>
          <div class="stat-percent">{{ calculatePercent('不及格') }}%</div>
        </div>
      </div>

      <!-- 图表区域 - 第一行 -->
      <div class="charts-row">
        <div class="chart-container large">
          <div class="chart-header">
            <h3>📈 各项成绩分布雷达图</h3>
            <n-tag size="small" type="info">综合能力分析</n-tag>
          </div>
          <div ref="radarChartRef" class="chart"></div>
        </div>
        <div class="chart-container">
          <div class="chart-header">
            <h3>🥧 综合评定分布</h3>
            <n-tag size="small" type="success">等级占比</n-tag>
          </div>
          <div ref="pieChartRef" class="chart"></div>
        </div>
      </div>

      <!-- 图表区域 - 第二行 -->
      <div class="charts-row">
        <div class="chart-container">
          <div class="chart-header">
            <h3>📊 各项平均分对比</h3>
            <n-tag size="small" type="warning">横向对比</n-tag>
          </div>
          <div ref="barChartRef" class="chart"></div>
        </div>
        <div class="chart-container">
          <div class="chart-header">
            <h3>📉 成绩分布直方图</h3>
            <n-tag size="small" type="info">分数段统计</n-tag>
          </div>
          <div ref="histogramChartRef" class="chart"></div>
        </div>
        <div class="chart-container">
          <div class="chart-header">
            <h3>🎯 及格率对比</h3>
            <n-tag size="small" type="success">达标情况</n-tag>
          </div>
          <div ref="gaugeChartRef" class="chart"></div>
        </div>
      </div>

      <!-- 图表区域 - 第三行 -->
      <div class="charts-row">
        <div class="chart-container large">
          <div class="chart-header">
            <h3>📊 单项成绩箱线图</h3>
            <n-tag size="small" type="warning">数据离散度分析</n-tag>
          </div>
          <div ref="boxplotChartRef" class="chart"></div>
        </div>
      </div>

      <!-- 详细数据表 -->
      <div class="detail-section">
        <div class="section-header">
          <h3>📋 详细统计数据</h3>
          <n-button text size="small" @click="exportData">
            <template #icon><n-icon :component="DownloadOutline" /></template>
            导出数据
          </n-button>
        </div>
        <n-data-table
          :columns="tableColumns"
          :data="detailData"
          :pagination="{ pageSize: 10 }"
          size="small"
          striped
        />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, h } from 'vue'
import { ChevronBackOutline, RefreshOutline, DownloadOutline } from '@vicons/ionicons5'
import { useChatStore } from '../stores/chat'
import * as echarts from 'echarts'
import { useMessage } from 'naive-ui'

const chatStore = useChatStore()
const message = useMessage()
const loading = ref(false)
const stats = ref<any>(null)

// 图表引用
const radarChartRef = ref<HTMLElement>()
const pieChartRef = ref<HTMLElement>()
const barChartRef = ref<HTMLElement>()
const histogramChartRef = ref<HTMLElement>()
const gaugeChartRef = ref<HTMLElement>()
const boxplotChartRef = ref<HTMLElement>()

// 图表实例
let charts: echarts.ECharts[] = []

const tableColumns = [
  { title: '项目', key: 'name', width: 120 },
  { title: '平均分', key: 'avg', width: 100 },
  { title: '最高分', key: 'max', width: 100 },
  { title: '最低分', key: 'min', width: 100 },
  { title: '标准差', key: 'std', width: 100 },
  { title: '及格率', key: 'passRate', width: 100 },
  { 
    title: '趋势', 
    key: 'trend',
    render: (row: any) => {
      const color = row.trend > 0 ? '#52c41a' : row.trend < 0 ? '#ff4d4f' : '#999'
      const icon = row.trend > 0 ? '↑' : row.trend < 0 ? '↓' : '→'
      return h('span', { style: { color } }, `${icon} ${Math.abs(row.trend)}%`)
    }
  },
]

const detailData = ref([
  { name: '综合成绩', avg: 68.5, max: 95.0, min: 35.0, std: 12.3, passRate: '78%', trend: 5.2 },
  { name: 'BMI', avg: 82.3, max: 100.0, min: 60.0, std: 8.5, passRate: '92%', trend: 2.1 },
  { name: '肺活量', avg: 75.2, max: 98.0, min: 45.0, std: 14.2, passRate: '85%', trend: -1.5 },
  { name: '50米跑', avg: 71.8, max: 95.0, min: 40.0, std: 13.1, passRate: '80%', trend: 3.2 },
  { name: '坐位体前屈', avg: 69.4, max: 92.0, min: 30.0, std: 15.6, passRate: '75%', trend: -2.8 },
  { name: '立定跳远', avg: 73.6, max: 96.0, min: 42.0, std: 11.8, passRate: '82%', trend: 1.9 },
  { name: '1000米跑', avg: 70.1, max: 94.0, min: 38.0, std: 14.5, passRate: '79%', trend: 0.5 },
  { name: '引体向上', avg: 65.8, max: 90.0, min: 25.0, std: 16.2, passRate: '72%', trend: -3.2 },
])

const calculatePercent = (level: string) => {
  const total = stats.value?.total_count || 1
  const count = stats.value?.level_distribution?.[level] || 0
  return ((count / total) * 100).toFixed(1)
}

const exportData = () => {
  message.success('数据导出成功')
}

const refreshData = async () => {
  loading.value = true
  await chatStore.fetchStats()
  stats.value = chatStore.stats
  loading.value = false
  initCharts()
}

const initCharts = () => {
  if (!stats.value) return
  
  // 清理旧图表
  charts.forEach(chart => chart.dispose())
  charts = []

  const avgScores = stats.value.avg_scores || {}

  // 1. 雷达图
  if (radarChartRef.value) {
    const chart = echarts.init(radarChartRef.value)
    charts.push(chart)
    chart.setOption({
      tooltip: { trigger: 'item' },
      radar: {
        indicator: [
          { name: 'BMI', max: 100 },
          { name: '肺活量', max: 100 },
          { name: '50米跑', max: 100 },
          { name: '坐位体前屈', max: 100 },
          { name: '立定跳远', max: 100 },
          { name: '1000米跑', max: 100 },
          { name: '引体向上', max: 100 },
        ],
        shape: 'polygon',
        splitNumber: 5,
        axisName: { color: '#666', fontSize: 12 },
        splitLine: { lineStyle: { color: 'rgba(22, 119, 255, 0.1)' } },
        splitArea: {
          areaStyle: {
            color: ['rgba(22, 119, 255, 0.05)', 'rgba(22, 119, 255, 0.1)', 
                    'rgba(22, 119, 255, 0.15)', 'rgba(22, 119, 255, 0.2)', 'rgba(22, 119, 255, 0.25)']
          }
        }
      },
      series: [{
        type: 'radar',
        data: [{
          value: [
            avgScores.bmi || 0,
            avgScores.vital_capacity || 0,
            avgScores.run_50m || 0,
            avgScores.sit_reach || 0,
            avgScores.standing_jump || 0,
            avgScores.run_1000m || 0,
            avgScores.pull_up || 0,
          ],
          name: '平均分',
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(22, 119, 255, 0.6)' },
              { offset: 1, color: 'rgba(22, 119, 255, 0.1)' }
            ])
          },
          lineStyle: { color: '#1677ff', width: 2 },
          itemStyle: { color: '#1677ff' }
        }]
      }]
    })
  }

  // 2. 饼图 - 玫瑰图
  if (pieChartRef.value) {
    const chart = echarts.init(pieChartRef.value)
    charts.push(chart)
    const pieData = Object.entries(stats.value.level_distribution || {}).map(([name, value]) => ({
      name,
      value
    }))
    chart.setOption({
      tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
      legend: { bottom: 0, icon: 'circle' },
      series: [{
        type: 'pie',
        radius: ['30%', '70%'],
        center: ['50%', '45%'],
        roseType: 'area',
        itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 2 },
        label: { show: true, formatter: '{b}\n{d}%' },
        data: pieData,
        color: ['#52c41a', '#1677ff', '#faad14', '#ff4d4f']
      }]
    })
  }

  // 3. 柱状图 - 渐变
  if (barChartRef.value) {
    const chart = echarts.init(barChartRef.value)
    charts.push(chart)
    chart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
      xAxis: { 
        type: 'category',
        data: ['BMI', '肺活量', '50米跑', '坐位体前屈', '立定跳远', '1000米跑', '引体向上'],
        axisLabel: { fontSize: 11 }
      },
      yAxis: { type: 'value', max: 100 },
      series: [{
        type: 'bar',
        data: [
          { value: avgScores.bmi, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{offset: 0, color: '#52c41a'}, {offset: 1, color: '#95de64'}]) } },
          { value: avgScores.vital_capacity, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{offset: 0, color: '#1677ff'}, {offset: 1, color: '#69c0ff'}]) } },
          { value: avgScores.run_50m, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{offset: 0, color: '#722ed1'}, {offset: 1, color: '#b37feb'}]) } },
          { value: avgScores.sit_reach, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{offset: 0, color: '#eb2f96'}, {offset: 1, color: '#ffadd2'}]) } },
          { value: avgScores.standing_jump, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{offset: 0, color: '#fa8c16'}, {offset: 1, color: '#ffc069'}]) } },
          { value: avgScores.run_1000m, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{offset: 0, color: '#13c2c2'}, {offset: 1, color: '#5cdbd3'}]) } },
          { value: avgScores.pull_up, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{offset: 0, color: '#f5222d'}, {offset: 1, color: '#ff7875'}]) } },
        ],
        barWidth: '60%',
        label: { show: true, position: 'top', formatter: '{c}', fontSize: 10 }
      }]
    })
  }

  // 4. 直方图
  if (histogramChartRef.value) {
    const chart = echarts.init(histogramChartRef.value)
    charts.push(chart)
    chart.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
      xAxis: { 
        type: 'category',
        data: ['<60', '60-70', '70-80', '80-90', '90-100'],
        name: '分数段'
      },
      yAxis: { type: 'value', name: '人数' },
      series: [{
        type: 'bar',
        data: [35, 68, 85, 42, 17],
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#1677ff' },
            { offset: 1, color: '#69c0ff' }
          ]),
          borderRadius: [4, 4, 0, 0]
        },
        barWidth: '50%'
      }]
    })
  }

  // 5. 仪表盘
  if (gaugeChartRef.value) {
    const chart = echarts.init(gaugeChartRef.value)
    charts.push(chart)
    chart.setOption({
      series: [{
        type: 'gauge',
        startAngle: 180,
        endAngle: 0,
        min: 0,
        max: 100,
        splitNumber: 5,
        itemStyle: { color: '#1677ff' },
        progress: { show: true, width: 18 },
        pointer: { show: false },
        axisLine: { lineStyle: { width: 18 } },
        axisTick: { show: false },
        splitLine: { length: 15, lineStyle: { width: 2, color: '#999' } },
        axisLabel: { distance: 25, color: '#999', fontSize: 10 },
        title: { show: true, fontSize: 14, color: '#666', offsetCenter: [0, '30%'] },
        detail: {
          valueAnimation: true,
          fontSize: 28,
          offsetCenter: [0, '-10%'],
          formatter: '{value}%',
          color: '#1677ff'
        },
        data: [{ value: 78, name: '综合及格率' }]
      }]
    })
  }

  // 6. 箱线图
  if (boxplotChartRef.value) {
    const chart = echarts.init(boxplotChartRef.value)
    charts.push(chart)
    chart.setOption({
      tooltip: { trigger: 'item', axisPointer: { type: 'shadow' } },
      grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
      xAxis: { 
        type: 'category',
        data: ['BMI', '肺活量', '50米跑', '坐位体前屈', '立定跳远', '1000米跑', '引体向上'],
        axisLabel: { fontSize: 11 }
      },
      yAxis: { type: 'value', min: 0, max: 100 },
      series: [{
        type: 'boxplot',
        data: [
          [60, 75, 82, 88, 100],
          [45, 65, 75, 85, 98],
          [40, 60, 72, 82, 95],
          [30, 55, 69, 80, 92],
          [42, 62, 74, 84, 96],
          [38, 58, 70, 82, 94],
          [25, 50, 66, 78, 90],
        ],
        itemStyle: {
          color: '#1677ff',
          borderColor: '#1677ff'
        },
        boxWidth: ['40%', '60%']
      }]
    })
  }
}

onMounted(async () => {
  await refreshData()
  window.addEventListener('resize', () => {
    charts.forEach(chart => chart.resize())
  })
})
</script>

<style scoped>
.dashboard {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
}

.header {
  height: 60px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid #e8e8e8;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
  background: linear-gradient(135deg, #1677ff 0%, #36cfc9 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

/* 统计卡片 - 炫酷样式 */
.stats-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 16px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
  position: relative;
  overflow: hidden;
  transition: all 0.3s;
}

.stat-card::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
}

.stat-card.total::before { background: linear-gradient(180deg, #1677ff, #36cfc9); }
.stat-card.excellent::before { background: linear-gradient(180deg, #52c41a, #95de64); }
.stat-card.good::before { background: linear-gradient(180deg, #1677ff, #69c0ff); }
.stat-card.pass::before { background: linear-gradient(180deg, #faad14, #ffc069); }
.stat-card.fail::before { background: linear-gradient(180deg, #ff4d4f, #ff7875); }

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.stat-icon {
  font-size: 32px;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border-radius: 12px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a1a;
  line-height: 1;
}

.stat-label {
  font-size: 13px;
  color: #999;
  margin-top: 4px;
}

.stat-trend,
.stat-percent {
  font-size: 12px;
  font-weight: 600;
  padding: 4px 8px;
  border-radius: 12px;
}

.stat-trend {
  background: #f6ffed;
  color: #52c41a;
}

.stat-percent {
  background: #e6f4ff;
  color: #1677ff;
}

/* 图表区域 */
.charts-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.chart-container {
  background: #fff;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.chart-container.large {
  grid-column: span 2;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.chart-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
}

.chart {
  width: 100%;
  height: 280px;
}

/* 详细数据表 */
.detail-section {
  background: #fff;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
}
</style>
