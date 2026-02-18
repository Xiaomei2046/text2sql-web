<template>
  <n-card title="⚡ 快捷查询" size="small">
    <n-space vertical>
      <n-text depth="3" style="font-size: 12px;">
        点击以下问题快速查询：
      </n-text>

      <n-divider style="margin: 8px 0;" />

      <n-space vertical size="small">
        <n-button
          v-for="query in quickQueries"
          :key="query.id"
          text
          tag="a"
          @click="handleQueryClick(query.question)"
          style="justify-content: flex-start; text-align: left;"
        >
          <template #icon>
            <n-icon :component="query.icon" />
          </template>
          {{ query.label }}
        </n-button>
      </n-space>

      <n-divider style="margin: 8px 0;" />

      <n-text depth="3" style="font-size: 12px;">
        💡 智能问答示例：
      </n-text>

      <n-space vertical size="small">
        <n-button
          v-for="chat in quickChats"
          :key="chat.id"
          text
          tag="a"
          @click="handleChatClick(chat.question)"
          style="justify-content: flex-start; text-align: left;"
        >
          <template #icon>
            <n-icon :component="chat.icon" />
          </template>
          {{ chat.label }}
        </n-button>
      </n-space>
    </n-space>
  </n-card>

  <n-card title="📚 数据字典" size="small" style="margin-top: 16px;">
    <n-collapse>
      <n-collapse-item title="体测项目说明">
        <n-list size="small">
          <n-list-item>
            <n-thing title="BMI (身高体重指数)" description="体重(kg) / 身高(m)²" />
          </n-list-item>
          <n-list-item>
            <n-thing title="肺活量" description="反映呼吸系统机能，单位：毫升(ml)" />
          </n-list-item>
          <n-list-item>
            <n-thing title="50米跑" description="反映速度和爆发力，单位：秒" />
          </n-list-item>
          <n-list-item>
            <n-thing title="坐位体前屈" description="反映柔韧性，单位：厘米(cm)" />
          </n-list-item>
          <n-list-item>
            <n-thing title="立定跳远" description="反映下肢爆发力，单位：厘米(cm)" />
          </n-list-item>
          <n-list-item>
            <n-thing title="1000米跑" description="反映心肺耐力，格式：分'秒" />
          </n-list-item>
          <n-list-item>
            <n-thing title="引体向上" description="反映上肢力量，单位：个" />
          </n-list-item>
        </n-list>
      </n-collapse-item>

      <n-collapse-item title="等级标准">
        <n-list size="small">
          <n-list-item>
            <n-tag type="success">优秀</n-tag>
            <n-text depth="3"> ≥ 90分</n-text>
          </n-list-item>
          <n-list-item>
            <n-tag type="info">良好</n-tag>
            <n-text depth="3"> 80-89分</n-text>
          </n-list-item>
          <n-list-item>
            <n-tag type="warning">及格</n-tag>
            <n-text depth="3"> 60-79分</n-text>
          </n-list-item>
          <n-list-item>
            <n-tag type="error">不及格</n-tag>
            <n-text depth="3"> &lt; 60分</n-text>
          </n-list-item>
        </n-list>
      </n-collapse-item>
    </n-collapse>
  </n-card>
</template>

<script setup lang="ts">
import {
  SearchOutline,
  TrendingUpOutline,
  PeopleOutline,
  FitnessOutline,
  HelpCircleOutline,
  SchoolOutline
} from '@vicons/ionicons5'
import { useChatStore } from '../stores/chat'

const chatStore = useChatStore()

const quickQueries = [
  { id: 1, label: '引体向上不及格的有多少人？', question: '引体向上不及格的有多少人？', icon: PeopleOutline },
  { id: 2, label: '1000米跑成绩前10名是谁？', question: '1000米跑成绩前10名是谁？', icon: TrendingUpOutline },
  { id: 3, label: '各综合评定等级的人数分布', question: '各综合评定等级的人数分布', icon: SearchOutline },
  { id: 4, label: '立定跳远平均分是多少？', question: '立定跳远平均分是多少？', icon: FitnessOutline },
  { id: 5, label: 'BMI优秀的学生有哪些？', question: 'BMI优秀的学生有哪些？', icon: SearchOutline },
  { id: 6, label: '肺活量最低的前5名学生', question: '肺活量最低的前5名学生', icon: TrendingUpOutline },
]

const quickChats = [
  { id: 1, label: '如何提高立定跳远成绩？', question: '如何提高立定跳远成绩？', icon: HelpCircleOutline },
  { id: 2, label: '引体向上训练建议', question: '引体向上训练建议', icon: FitnessOutline },
  { id: 3, label: '初一男生体测标准是什么？', question: '初一男生体测标准是什么？', icon: SchoolOutline },
  { id: 4, label: '如何提升1000米跑成绩？', question: '如何提升1000米跑成绩？', icon: HelpCircleOutline },
]

const handleQueryClick = (question: string) => {
  chatStore.sendQuery(question)
}

const handleChatClick = (question: string) => {
  chatStore.sendChat(question)
}
</script>
