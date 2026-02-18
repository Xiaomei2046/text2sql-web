<template>
  <n-card class="chat-card" :bordered="false">
    <div class="chat-container">
      <!-- 消息列表 -->
      <div class="message-list" ref="messageListRef">
        <div v-if="!chatStore.hasMessages" class="welcome">
          <n-empty description="开始对话吧！">
            <template #icon>
              <n-icon size="48" :component="ChatbubbleOutline" />
            </template>
            <template #extra>
              <n-space vertical>
                <n-text depth="3">
                  您可以问我：<br>
                  - "引体向上不及格的有多少人？"<br>
                  - "1000米跑成绩前10名是谁？"<br>
                  - "如何提高立定跳远成绩？"
                </n-text>
              </n-space>
            </template>
          </n-empty>
        </div>

        <div
          v-for="message in chatStore.messages"
          :key="message.id"
          class="message"
          :class="message.type"
        >
          <n-card
            :class="['message-card', message.type]"
            size="small"
            :bordered="false"
          >
            <div class="message-header">
              <n-avatar
                :size="32"
                :src="message.type === 'user' ? '/user-avatar.png' : '/ai-avatar.png'"
              >
                {{ message.type === 'user' ? '👤' : '🤖' }}
              </n-avatar>
              <span class="message-type">
                {{ message.type === 'user' ? '您' : 'AI助手' }}
              </span>
            </div>

            <div class="message-content">
              <n-spin v-if="message.isLoading" size="small" />
              <template v-else>
                <n-text>{{ message.content }}</n-text>

                <!-- SQL展示 -->
                <n-collapse v-if="message.sql" class="sql-collapse">
                  <n-collapse-item title="查看生成的SQL">
                    <n-code :code="message.sql" language="sql" />
                  </n-collapse-item>
                </n-collapse>

                <!-- 数据表格 -->
                <n-data-table
                  v-if="message.data && message.data.length > 0"
                  :data="message.data"
                  :columns="generateColumns(message.data)"
                  :pagination="{ pageSize: 5 }"
                  size="small"
                  class="data-table"
                />
              </template>
            </div>
          </n-card>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <n-input-group>
          <n-input
            v-model:value="inputMessage"
            type="text"
            placeholder="输入您的问题，例如：引体向上不及格的有多少人？"
            :disabled="chatStore.isLoading"
            @keyup.enter="handleSend"
            size="large"
          />
          <n-button
            type="primary"
            size="large"
            :loading="chatStore.isLoading"
            @click="handleSend"
          >
            发送
          </n-button>
        </n-input-group>

        <n-space justify="center" style="margin-top: 8px;">
          <n-radio-group v-model:value="queryMode" size="small">
            <n-radio-button value="query">🔍 数据查询</n-radio-button>
            <n-radio-button value="chat">💬 智能问答</n-radio-button>
          </n-radio-group>
          <n-button
            v-if="chatStore.hasMessages"
            size="small"
            text
            @click="chatStore.clearMessages"
          >
            清空对话
          </n-button>
        </n-space>
      </div>
    </div>
  </n-card>
</template>

<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import { ChatbubbleOutline } from '@vicons/ionicons5'
import { useChatStore } from '../stores/chat'

const chatStore = useChatStore()
const inputMessage = ref('')
const queryMode = ref<'query' | 'chat'>('query')
const messageListRef = ref<HTMLElement>()

const handleSend = async () => {
  if (!inputMessage.value.trim() || chatStore.isLoading) return

  const question = inputMessage.value.trim()
  inputMessage.value = ''

  if (queryMode.value === 'query') {
    await chatStore.sendQuery(question)
  } else {
    await chatStore.sendChat(question)
  }
}

const generateColumns = (data: any[]) => {
  if (!data || data.length === 0) return []

  return Object.keys(data[0]).map(key => ({
    title: key,
    key: key,
    ellipsis: {
      tooltip: true
    }
  }))
}

// 自动滚动到底部
watch(() => chatStore.messages.length, async () => {
  await nextTick()
  if (messageListRef.value) {
    messageListRef.value.scrollTop = messageListRef.value.scrollHeight
  }
})
</script>

<style scoped>
.chat-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 160px);
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.welcome {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.message {
  margin-bottom: 16px;
}

.message-card {
  max-width: 90%;
}

.message-card.user {
  margin-left: auto;
  background-color: var(--n-color-target);
}

.message-card.assistant {
  margin-right: auto;
  background-color: var(--n-color-embedded);
}

.message-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.message-type {
  font-size: 12px;
  color: var(--n-text-color-3);
}

.message-content {
  margin-left: 40px;
}

.sql-collapse {
  margin-top: 12px;
}

.data-table {
  margin-top: 12px;
}

.input-area {
  padding: 16px;
  border-top: 1px solid var(--n-border-color);
}
</style>
