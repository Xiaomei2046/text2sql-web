<template>
  <div class="chat-view">
    <!-- 窄边栏 -->
    <aside class="sidebar">
      <div class="sidebar-top">
        <div class="logo" @click="$router.push('/')">
          <span class="logo-icon">🏃</span>
          <span class="logo-text">体测AI</span>
        </div>
        <n-button block size="small" class="new-chat" @click="startNewChat">
          <template #icon><n-icon :component="AddOutline" size="14"/></template>
          新对话
        </n-button>
      </div>
      
      <div class="sidebar-nav">
        <div class="nav-item" @click="$router.push('/dashboard')">
          <n-icon :component="BarChartOutline" size="16"/>
          <span>数据概览</span>
        </div>
        <div class="nav-item" @click="$router.push('/settings')">
          <n-icon :component="SettingsOutline" size="16"/>
          <span>设置</span>
        </div>
      </div>
    </aside>

    <!-- 主区域 -->
    <main class="main">
      <!-- 顶部栏 -->
      <header class="header">
        <div class="header-left">
          <n-tag :type="queryMode === 'query' ? 'info' : 'success'" size="small" round>
            {{ queryMode === 'query' ? '🔍 数据查询' : '💬 智能问答' }}
          </n-tag>
        </div>
        <div class="header-right">
          <n-select
            v-model:value="currentProvider"
            :options="providerOptions"
            size="tiny"
            style="width: 100px"
            @update:value="handleProviderChange"
          />
          <div class="avatar" @click="$router.push('/settings')">👤</div>
        </div>
      </header>

      <!-- 消息区 -->
      <div class="messages" ref="messagesRef">
        <!-- 欢迎页 -->
        <div v-if="!chatStore.hasMessages" class="welcome">
          <div class="welcome-content">
            <div class="brand">
              <div class="brand-icon">🏃</div>
              <h1>体测数据智查</h1>
              <p>基于大语言模型的体测数据查询与问答系统</p>
            </div>
            
            <div class="quick-actions">
              <div class="action-row">
                <div class="action-card" @click="useQuickQuery('引体向上不及格的有多少人？')">
                  <div class="action-icon" style="background: #fff2f0;">🔥</div>
                  <span>不及格统计</span>
                </div>
                <div class="action-card" @click="useQuickQuery('1000米跑成绩前10名是谁？')">
                  <div class="action-icon" style="background: #f0f5ff;">🏃</div>
                  <span>成绩排名</span>
                </div>
                <div class="action-card" @click="useQuickQuery('各综合评定等级的人数分布')">
                  <div class="action-icon" style="background: #f6ffed;">📊</div>
                  <span>等级分布</span>
                </div>
                <div class="action-card" @click="useQuickQuery('如何提高立定跳远成绩？')">
                  <div class="action-icon" style="background: #f9f0ff;">💡</div>
                  <span>训练建议</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 消息列表 -->
        <template v-else>
          <div v-for="msg in chatStore.messages" :key="msg.id" class="message" :class="msg.type">
            <div class="message-avatar" :class="msg.type">
              {{ msg.type === 'user' ? '👤' : '🤖' }}
            </div>
            <div class="message-box">
              <div class="message-meta">
                <span class="name">{{ msg.type === 'user' ? '您' : 'AI助手' }}</span>
                <span v-if="msg.sql" class="tag query">查询</span>
                <span v-else-if="!msg.data" class="tag chat">问答</span>
              </div>
              <div class="message-body" :class="msg.type">
                <n-spin v-if="msg.isLoading" size="small"/>
                <template v-else>
                  <div class="content">{{ msg.content }}</div>
                  
                  <div v-if="msg.sql" class="sql-block">
                    <div class="sql-header">
                      <span>SQL</span>
                      <n-button text size="tiny" @click="copySQL(msg.sql)">复制</n-button>
                    </div>
                    <code>{{ msg.sql }}</code>
                  </div>

                  <n-data-table
                    v-if="msg.data?.length"
                    :data="msg.data"
                    :columns="makeColumns(msg.data)"
                    :pagination="{ pageSize: 5 }"
                    size="small"
                    striped
                    class="msg-table"
                  />
                </template>
              </div>
            </div>
          </div>
        </template>
      </div>

      <!-- 输入区 -->
      <div class="input-area">
        <div class="input-box">
          <div class="quick-tags">
            <span 
              v-for="tag in quickTags" 
              :key="tag.id" 
              class="tag-item"
              @click="useQuickQuery(tag.q)"
            >
              {{ tag.label }}
            </span>
          </div>
          
          <div class="mode-switch">
            <span 
              class="mode-item" 
              :class="{ active: queryMode === 'query' }"
              @click="queryMode = 'query'"
            >
              <n-icon :component="SearchOutline" size="12"/> 查数据
            </span>
            <span 
              class="mode-item" 
              :class="{ active: queryMode === 'chat' }"
              @click="queryMode = 'chat'"
            >
              <n-icon :component="ChatbubbleOutline" size="12"/> 问问题
            </span>
          </div>

          <div class="input-wrap">
            <textarea
              v-model="inputMessage"
              :placeholder="queryMode === 'query' ? '输入查询问题...' : '输入你想了解的问题...'"
              @keydown.enter.prevent="send"
              rows="1"
              ref="textareaRef"
            />
            <button 
              class="send-btn" 
              :disabled="!inputMessage.trim() || chatStore.isLoading"
              @click="send"
            >
              <n-icon :component="SendOutline" size="16"/>
            </button>
          </div>
          <div class="input-hint">Enter 发送 · Shift+Enter 换行</div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick, onMounted } from 'vue'
import { 
  SendOutline, AddOutline, SearchOutline, ChatbubbleOutline,
  BarChartOutline, SettingsOutline
} from '@vicons/ionicons5'
import { useChatStore } from '../stores/chat'
import { useMessage } from 'naive-ui'

const chatStore = useChatStore()
const message = useMessage()
const inputMessage = ref('')
const queryMode = ref<'query' | 'chat'>('query')
const messagesRef = ref<HTMLElement>()
const textareaRef = ref<HTMLTextAreaElement>()
const currentProvider = ref('openai')

const providerOptions = [
  { label: 'OpenAI', value: 'openai' },
  { label: 'DeepSeek', value: 'deepseek' },
  { label: '通义千问', value: 'qwen' },
  { label: 'Ollama', value: 'ollama' },
]

const quickTags = [
  { id: 1, label: '引体向上不及格', q: '引体向上不及格的有多少人？' },
  { id: 2, label: '1000米跑前10', q: '1000米跑成绩前10名是谁？' },
  { id: 3, label: '等级分布', q: '各综合评定等级的人数分布' },
  { id: 4, label: '如何提高立定跳远', q: '如何提高立定跳远成绩？' },
  { id: 5, label: '体测标准', q: '初一男生体测标准是什么？' },
]

onMounted(async () => {
  await chatStore.fetchProviders()
  currentProvider.value = chatStore.currentProvider
})

const useQuickQuery = (q: string) => {
  inputMessage.value = q
  send()
}

const startNewChat = () => {
  chatStore.clearMessages()
  inputMessage.value = ''
}

const send = async () => {
  if (!inputMessage.value.trim() || chatStore.isLoading) return
  const q = inputMessage.value.trim()
  inputMessage.value = ''
  
  if (queryMode.value === 'query') {
    await chatStore.sendQuery(q)
  } else {
    await chatStore.sendChat(q)
  }
}

const copySQL = (sql: string) => {
  navigator.clipboard.writeText(sql)
  message.success('已复制')
}

const handleProviderChange = (v: string) => {
  chatStore.setProvider(v)
}

const makeColumns = (data: any[]) => {
  if (!data?.length) return []
  return Object.keys(data[0]).map(k => ({
    title: k,
    key: k,
    ellipsis: { tooltip: true }
  }))
}

watch(() => chatStore.messages.length, () => {
  nextTick(() => {
    messagesRef.value && (messagesRef.value.scrollTop = messagesRef.value.scrollHeight)
  })
})
</script>

<style scoped>
.chat-view {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
  background: #fafafa;
}

/* 侧边栏 - 更窄 */
.sidebar {
  width: 160px;
  min-width: 160px;
  background: #fff;
  border-right: 1px solid #e5e5e5;
  display: flex;
  flex-direction: column;
  padding: 12px 10px;
  flex-shrink: 0;
}

.sidebar-top {
  margin-bottom: 16px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
  cursor: pointer;
}

.logo-icon {
  font-size: 20px;
}

.logo-text {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
}

.new-chat {
  font-size: 12px;
}

.sidebar-nav {
  margin-top: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
  color: #666;
  transition: all 0.2s;
}

.nav-item:hover {
  background: #f5f5f5;
  color: #1677ff;
}

/* 主区域 */
.main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
}

/* 顶部栏 */
.header {
  height: 44px;
  min-height: 44px;
  background: #fff;
  border-bottom: 1px solid #e5e5e5;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 16px;
  flex-shrink: 0;
}

.header-left, .header-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.avatar {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: #1677ff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  cursor: pointer;
}

/* 消息区 */
.messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  min-height: 0;
}

/* 欢迎页 */
.welcome {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100%;
}

.welcome-content {
  text-align: center;
  max-width: 480px;
  padding: 20px;
}

.brand {
  margin-bottom: 32px;
}

.brand-icon {
  font-size: 40px;
  margin-bottom: 12px;
}

.brand h1 {
  font-size: 24px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 6px;
}

.brand p {
  font-size: 13px;
  color: #999;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.action-row {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.action-card {
  flex: 1;
  max-width: 100px;
  background: #fff;
  border: 1px solid #e5e5e5;
  border-radius: 10px;
  padding: 12px 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.action-card:hover {
  border-color: #1677ff;
  box-shadow: 0 4px 12px rgba(22, 119, 255, 0.1);
  transform: translateY(-2px);
}

.action-icon {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  margin: 0 auto 8px;
}

.action-card span {
  font-size: 12px;
  color: #333;
  font-weight: 500;
}

/* 消息 */
.message {
  display: flex;
  gap: 10px;
  max-width: 640px;
  margin: 0 auto 16px;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  flex-shrink: 0;
}

.message-avatar.user {
  background: #1677ff;
}

.message-avatar.assistant {
  background: #722ed1;
}

.message-box {
  flex: 1;
  min-width: 0;
}

.message-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
  font-size: 11px;
}

.message.user .message-meta {
  justify-content: flex-end;
}

.name {
  color: #999;
}

.tag {
  font-size: 10px;
  padding: 1px 5px;
  border-radius: 3px;
}

.tag.query {
  background: #e6f4ff;
  color: #1677ff;
}

.tag.chat {
  background: #f6ffed;
  color: #52c41a;
}

.message-body {
  padding: 10px 14px;
  border-radius: 10px;
  font-size: 13px;
  line-height: 1.5;
}

.message-body.user {
  background: #1677ff;
  color: #fff;
}

.message-body.assistant {
  background: #fff;
  border: 1px solid #e5e5e5;
}

.sql-block {
  margin-top: 10px;
  background: #1a1a1a;
  border-radius: 6px;
  overflow: hidden;
}

.sql-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 10px;
  background: #2a2a2a;
  font-size: 10px;
  color: #999;
}

.sql-block code {
  display: block;
  padding: 10px;
  color: #d4d4d4;
  font-family: monospace;
  font-size: 11px;
  overflow-x: auto;
}

.msg-table {
  margin-top: 10px;
}

/* 输入区 */
.input-area {
  border-top: 1px solid #e5e5e5;
  background: #fff;
  padding: 12px 16px 16px;
  flex-shrink: 0;
}

.input-box {
  max-width: 640px;
  margin: 0 auto;
}

.quick-tags {
  display: flex;
  gap: 6px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.tag-item {
  font-size: 11px;
  padding: 3px 8px;
  background: #f5f5f5;
  border-radius: 10px;
  cursor: pointer;
  color: #666;
  transition: all 0.2s;
}

.tag-item:hover {
  background: #e6f4ff;
  color: #1677ff;
}

.mode-switch {
  display: flex;
  gap: 12px;
  margin-bottom: 8px;
  padding: 0 2px;
}

.mode-item {
  display: flex;
  align-items: center;
  gap: 3px;
  font-size: 11px;
  color: #999;
  cursor: pointer;
  padding: 3px 6px;
  border-radius: 4px;
  transition: all 0.2s;
}

.mode-item:hover {
  color: #666;
}

.mode-item.active {
  color: #1677ff;
  background: #e6f4ff;
}

.input-wrap {
  display: flex;
  gap: 6px;
  background: #f5f5f5;
  border-radius: 10px;
  padding: 6px 10px;
  align-items: flex-end;
}

.input-wrap textarea {
  flex: 1;
  border: none;
  background: transparent;
  resize: none;
  font-size: 13px;
  line-height: 1.5;
  max-height: 100px;
  outline: none;
  padding: 2px 0;
}

.send-btn {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  border: none;
  background: #1677ff;
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
}

.send-btn:hover:not(:disabled) {
  background: #4096ff;
}

.send-btn:disabled {
  background: #d9d9d9;
  cursor: not-allowed;
}

.input-hint {
  text-align: center;
  font-size: 10px;
  color: #bbb;
  margin-top: 6px;
}
</style>
