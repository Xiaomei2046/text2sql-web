<template>
  <div class="settings">
    <!-- 顶部导航 -->
    <header class="header">
      <div class="header-left">
        <n-button text @click="$router.push('/chat')">
          <template #icon>
            <n-icon :component="ChevronBackOutline" />
          </template>
          返回对话
        </n-button>
        <h1 class="page-title">⚙️ 设置</h1>
      </div>
    </header>

    <!-- 主内容 -->
    <main class="main-content">
      <n-grid :cols="4" :x-gap="20">
        <!-- 左侧菜单 - 缩小宽度 -->
        <n-grid-item :span="1">
          <n-card class="menu-card" :bordered="false">
            <n-menu
              v-model:value="activeMenu"
              :options="menuOptions"
              @update:value="handleMenuChange"
              :collapsed="false"
              :collapsed-width="64"
              :icon-size="18"
            />
          </n-card>
        </n-grid-item>

        <!-- 右侧内容 -->
        <n-grid-item :span="3">
          <!-- LLM 设置 -->
          <n-card v-if="activeMenu === 'llm'" title="🤖 LLM 模型设置" class="setting-card" :bordered="false">
            <n-form :model="llmForm" label-placement="left" label-width="140px">
              <n-form-item label="当前提供商">
                <n-select
                  v-model:value="llmForm.provider"
                  :options="providerOptions"
                  @update:value="handleProviderChange"
                  style="width: 200px"
                />
              </n-form-item>

              <n-divider title-placement="left">API Key 配置</n-divider>

              <n-form-item label="OpenAI API Key">
                <n-input
                  v-model:value="llmForm.openaiKey"
                  type="password"
                  placeholder="sk-..."
                  show-password-on="mousedown"
                  style="width: 400px"
                />
              </n-form-item>

              <n-form-item label="DeepSeek API Key">
                <n-input
                  v-model:value="llmForm.deepseekKey"
                  type="password"
                  placeholder="输入 DeepSeek API Key"
                  show-password-on="mousedown"
                  style="width: 400px"
                />
              </n-form-item>

              <n-form-item label="通义千问 API Key">
                <n-input
                  v-model:value="llmForm.qwenKey"
                  type="password"
                  placeholder="输入通义千问 API Key"
                  show-password-on="mousedown"
                  style="width: 400px"
                />
              </n-form-item>

              <n-form-item label="Ollama 地址">
                <n-input
                  v-model:value="llmForm.ollamaUrl"
                  placeholder="http://localhost:11434"
                  style="width: 400px"
                />
              </n-form-item>

              <n-form-item>
                <n-button type="primary" @click="saveLLMSettings" size="large">
                  <template #icon><n-icon :component="SaveOutline" /></template>
                  保存设置
                </n-button>
              </n-form-item>
            </n-form>
          </n-card>

          <!-- 用户设置 -->
          <n-card v-else-if="activeMenu === 'user'" title="👤 用户信息" class="setting-card" :bordered="false">
            <n-form :model="userForm" label-placement="left" label-width="100px">
              <n-form-item label="用户名">
                <n-input v-model:value="userForm.username" placeholder="输入用户名" style="width: 300px" />
              </n-form-item>

              <n-form-item label="邮箱">
                <n-input v-model:value="userForm.email" placeholder="输入邮箱" style="width: 300px" />
              </n-form-item>

              <n-form-item label="手机号">
                <n-input v-model:value="userForm.phone" placeholder="输入手机号" style="width: 300px" />
              </n-form-item>

              <n-form-item label="角色">
                <n-tag type="info" size="large">体育老师</n-tag>
              </n-form-item>

              <n-form-item>
                <n-button type="primary" @click="saveUserSettings" size="large">
                  <template #icon><n-icon :component="SaveOutline" /></template>
                  保存信息
                </n-button>
              </n-form-item>
            </n-form>
          </n-card>

          <!-- 修改密码 -->
          <n-card v-else-if="activeMenu === 'password'" title="🔒 修改密码" class="setting-card" :bordered="false">
            <n-form :model="passwordForm" label-placement="left" label-width="120px">
              <n-form-item label="当前密码">
                <n-input
                  v-model:value="passwordForm.oldPassword"
                  type="password"
                  placeholder="输入当前密码"
                  style="width: 300px"
                />
              </n-form-item>

              <n-form-item label="新密码">
                <n-input
                  v-model:value="passwordForm.newPassword"
                  type="password"
                  placeholder="输入新密码"
                  style="width: 300px"
                />
              </n-form-item>

              <n-form-item label="确认新密码">
                <n-input
                  v-model:value="passwordForm.confirmPassword"
                  type="password"
                  placeholder="再次输入新密码"
                  style="width: 300px"
                />
              </n-form-item>

              <n-form-item>
                <n-button type="primary" @click="changePassword" size="large">
                  <template #icon><n-icon :component="KeyOutline" /></template>
                  修改密码
                </n-button>
              </n-form-item>
            </n-form>
          </n-card>

          <!-- 系统设置 -->
          <n-card v-else-if="activeMenu === 'system'" title="⚙️ 系统设置" class="setting-card" :bordered="false">
            <n-list :show-divider="false">
              <n-list-item>
                <n-thing title="🌙 深色模式" description="切换应用深色/浅色主题">
                  <template #action>
                    <n-switch v-model:value="systemForm.darkMode" />
                  </template>
                </n-thing>
              </n-list-item>

              <n-list-item>
                <n-thing title="💾 自动保存对话" description="自动保存对话历史记录">
                  <template #action>
                    <n-switch v-model:value="systemForm.autoSave" />
                  </template>
                </n-thing>
              </n-list-item>

              <n-list-item>
                <n-thing title="📝 显示 SQL" description="在查询结果中显示生成的 SQL">
                  <template #action>
                    <n-switch v-model:value="systemForm.showSQL" />
                  </template>
                </n-thing>
              </n-list-item>

              <n-list-item>
                <n-thing title="📄 每页记录数" description="设置查询结果每页显示的记录数">
                  <template #action>
                    <n-input-number v-model:value="systemForm.pageSize" :min="5" :max="50" />
                  </template>
                </n-thing>
              </n-list-item>
            </n-list>

            <div class="form-actions">
              <n-button type="primary" @click="saveSystemSettings" size="large">
                <template #icon><n-icon :component="SaveOutline" /></template>
                保存设置
              </n-button>
            </div>
          </n-card>

          <!-- 关于 -->
          <n-card v-else-if="activeMenu === 'about'" title="ℹ️ 关于" class="setting-card about-card" :bordered="false">
            <div class="about-content">
              <div class="about-logo">🏃</div>
              <h2>体测数据智能问答系统</h2>
              <p class="version">版本 1.0.0</p>
              <p class="description">
                基于 LLM 的体测数据查询和问答系统，支持自然语言转 SQL 查询和智能问答功能。
              </p>
              <n-divider />
              <n-descriptions :column="2" bordered label-placement="top">
                <n-descriptions-item label="技术栈">
                  Vue 3 + TypeScript + FastAPI + LangChain
                </n-descriptions-item>
                <n-descriptions-item label="数据库">
                  SQLite / PostgreSQL
                </n-descriptions-item>
                <n-descriptions-item label="LLM 支持">
                  OpenAI / DeepSeek / 通义千问 / Ollama
                </n-descriptions-item>
                <n-descriptions-item label="数据可视化">
                  ECharts
                </n-descriptions-item>
              </n-descriptions>
            </div>
          </n-card>
        </n-grid-item>
      </n-grid>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, h } from 'vue'
import { ChevronBackOutline, SaveOutline, KeyOutline } from '@vicons/ionicons5'
import { useChatStore } from '../stores/chat'
import { useMessage } from 'naive-ui'

const chatStore = useChatStore()
const message = useMessage()
const activeMenu = ref('llm')

const menuOptions = [
  { 
    label: 'LLM 模型', 
    key: 'llm', 
    icon: () => h('span', '🤖')
  },
  { 
    label: '用户信息', 
    key: 'user', 
    icon: () => h('span', '👤')
  },
  { 
    label: '修改密码', 
    key: 'password', 
    icon: () => h('span', '🔒')
  },
  { 
    label: '系统设置', 
    key: 'system', 
    icon: () => h('span', '⚙️')
  },
  { 
    label: '关于', 
    key: 'about', 
    icon: () => h('span', 'ℹ️')
  },
]

const providerOptions = [
  { label: 'OpenAI', value: 'openai' },
  { label: 'DeepSeek', value: 'deepseek' },
  { label: '通义千问', value: 'qwen' },
  { label: 'Ollama', value: 'ollama' },
]

const llmForm = ref({
  provider: 'openai',
  openaiKey: '',
  deepseekKey: '',
  qwenKey: '',
  ollamaUrl: 'http://localhost:11434',
})

const userForm = ref({
  username: '体育老师',
  email: 'teacher@school.com',
  phone: '138****8888',
})

const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const systemForm = ref({
  darkMode: false,
  autoSave: true,
  showSQL: true,
  pageSize: 10,
})

onMounted(async () => {
  await chatStore.fetchProviders()
  llmForm.value.provider = chatStore.currentProvider
})

const handleMenuChange = (key: string) => {
  activeMenu.value = key
}

const handleProviderChange = (value: string) => {
  chatStore.setProvider(value)
}

const saveLLMSettings = () => {
  message.success('LLM 设置已保存')
}

const saveUserSettings = () => {
  message.success('用户信息已保存')
}

const changePassword = () => {
  if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) {
    message.error('两次输入的密码不一致')
    return
  }
  message.success('密码修改成功')
  passwordForm.value = { oldPassword: '', newPassword: '', confirmPassword: '' }
}

const saveSystemSettings = () => {
  message.success('系统设置已保存')
}
</script>

<style scoped>
.settings {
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

.menu-card {
  position: sticky;
  top: 24px;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.menu-card :deep(.n-menu) {
  padding: 8px;
}

.menu-card :deep(.n-menu-item) {
  border-radius: 8px;
  margin-bottom: 4px;
}

.setting-card {
  min-height: 600px;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.form-actions {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #f0f0f0;
}

.about-card {
  display: flex;
  align-items: center;
  justify-content: center;
}

.about-content {
  text-align: center;
  padding: 40px 60px;
  max-width: 600px;
}

.about-logo {
  font-size: 80px;
  margin-bottom: 20px;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.about-content h2 {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #1a1a1a;
}

.version {
  color: #999;
  margin-bottom: 16px;
  font-size: 14px;
}

.description {
  color: #666;
  margin-bottom: 24px;
  line-height: 1.6;
}
</style>
