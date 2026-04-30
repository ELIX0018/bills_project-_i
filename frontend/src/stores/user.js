import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/services/api'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))
  const serverTimeOffset = ref(0)

  const isLoggedIn = computed(() => !!token.value)

  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setUserInfo = (info) => {
    userInfo.value = info
    localStorage.setItem('userInfo', JSON.stringify(info))
  }

  const logout = () => {
    token.value = ''
    userInfo.value = {}
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  const login = async (username, password) => {
    try {
      const response = await api.post('/auth/login', { username, password })
      setToken(response.data.access_token)
      setUserInfo(response.data.user)
      return { success: true, message: response.data.message }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.error || '登录失败，请稍后重试' 
      }
    }
  }

  const register = async (username, password) => {
    try {
      const response = await api.post('/auth/register', { username, password })
      return { success: true, message: response.data.message }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.error || '注册失败，请稍后重试' 
      }
    }
  }

  const syncServerTime = async () => {
    try {
      const response = await api.get('/time/sync')
      const serverTimestamp = response.data.timestamp * 1000
      const localTimestamp = Date.now()
      serverTimeOffset.value = serverTimestamp - localTimestamp
      return { success: true, offset: serverTimeOffset.value }
    } catch (error) {
      console.error('时间同步失败:', error)
      serverTimeOffset.value = 0
      return { success: false, offset: 0 }
    }
  }

  const getCurrentTime = () => {
    return new Date(Date.now() + serverTimeOffset.value)
  }

  const formatCurrentTime = () => {
    const now = getCurrentTime()
    const year = now.getFullYear()
    const month = String(now.getMonth() + 1).padStart(2, '0')
    const day = String(now.getDate()).padStart(2, '0')
    const hours = String(now.getHours()).padStart(2, '0')
    const minutes = String(now.getMinutes()).padStart(2, '0')
    const seconds = String(now.getSeconds()).padStart(2, '0')
    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
  }

  return {
    token,
    userInfo,
    serverTimeOffset,
    isLoggedIn,
    setToken,
    setUserInfo,
    logout,
    login,
    register,
    syncServerTime,
    getCurrentTime,
    formatCurrentTime
  }
})
