import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

export interface Message {
  id: string
  type: 'user' | 'assistant'
  content: string
  sql?: string
  data?: any[]
  isLoading?: boolean
}

export interface Stats {
  total_count: number
  level_distribution: Record<string, number>
  avg_scores: Record<string, number>
}

export const useChatStore = defineStore('chat', () => {
  // State
  const messages = ref<Message[]>([])
  const currentProvider = ref('openai')
  const providers = ref<{ id: string; name: string; model: string }[]>([])
  const stats = ref<Stats | null>(null)
  const isLoading = ref(false)

  // Getters
  const hasMessages = computed(() => messages.value.length > 0)

  // Actions
  const fetchProviders = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/providers`)
      providers.value = response.data.providers
      currentProvider.value = response.data.current
    } catch (error) {
      console.error('获取LLM提供商失败:', error)
    }
  }

  const setProvider = async (provider: string) => {
    try {
      await axios.post(`${API_BASE_URL}/api/providers/${provider}`)
      currentProvider.value = provider
    } catch (error) {
      console.error('切换LLM提供商失败:', error)
    }
  }

  const sendQuery = async (question: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: question
    }
    messages.value.push(userMessage)

    const loadingMessage: Message = {
      id: (Date.now() + 1).toString(),
      type: 'assistant',
      content: '正在思考...',
      isLoading: true
    }
    messages.value.push(loadingMessage)
    isLoading.value = true

    try {
      const response = await axios.post(`${API_BASE_URL}/api/query`, {
        question,
        provider: currentProvider.value
      })

      const index = messages.value.findIndex(m => m.id === loadingMessage.id)
      if (index !== -1) {
        messages.value[index] = {
          id: loadingMessage.id,
          type: 'assistant',
          content: response.data.error
            ? `查询出错: ${response.data.error}`
            : `查询结果 (${response.data.data?.length || 0} 条记录)`,
          sql: response.data.sql,
          data: response.data.data,
          isLoading: false
        }
      }
    } catch (error) {
      const index = messages.value.findIndex(m => m.id === loadingMessage.id)
      if (index !== -1) {
        messages.value[index] = {
          id: loadingMessage.id,
          type: 'assistant',
          content: '查询失败，请检查后端服务是否正常运行',
          isLoading: false
        }
      }
    } finally {
      isLoading.value = false
    }
  }

  const sendChat = async (question: string) => {
    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: question
    }
    messages.value.push(userMessage)

    const loadingMessage: Message = {
      id: (Date.now() + 1).toString(),
      type: 'assistant',
      content: '正在思考...',
      isLoading: true
    }
    messages.value.push(loadingMessage)
    isLoading.value = true

    try {
      const response = await axios.post(`${API_BASE_URL}/api/chat`, {
        question,
        provider: currentProvider.value
      })

      const index = messages.value.findIndex(m => m.id === loadingMessage.id)
      if (index !== -1) {
        messages.value[index] = {
          id: loadingMessage.id,
          type: 'assistant',
          content: response.data.answer,
          isLoading: false
        }
      }
    } catch (error) {
      const index = messages.value.findIndex(m => m.id === loadingMessage.id)
      if (index !== -1) {
        messages.value[index] = {
          id: loadingMessage.id,
          type: 'assistant',
          content: '回答失败，请检查后端服务是否正常运行',
          isLoading: false
        }
      }
    } finally {
      isLoading.value = false
    }
  }

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/stats`)
      stats.value = response.data
    } catch (error) {
      console.error('获取统计数据失败:', error)
    }
  }

  const clearMessages = () => {
    messages.value = []
  }

  return {
    messages,
    currentProvider,
    providers,
    stats,
    isLoading,
    hasMessages,
    fetchProviders,
    setProvider,
    sendQuery,
    sendChat,
    fetchStats,
    clearMessages
  }
})
