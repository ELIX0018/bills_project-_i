<template>
  <div class="page-container">
    <div style="margin-top: 60px;">
      <div class="page-header">
        <h1>生活记账</h1>
        <p>轻松记录每一笔收支</p>
      </div>
      
      <div class="card">
        <h3 style="text-align: center; margin-bottom: 24px; color: #1f2937;">登录账户</h3>
        
        <van-form @submit="handleLogin">
          <div class="form-group">
            <label>用户名</label>
            <input 
              v-model="form.username" 
              type="text" 
              class="input-field" 
              placeholder="请输入用户名"
              required
            />
          </div>
          
          <div class="form-group">
            <label>密码</label>
            <input 
              v-model="form.password" 
              type="password" 
              class="input-field" 
              placeholder="请输入密码"
              required
            />
          </div>
          
          <div style="margin-top: 30px;">
            <button type="submit" class="btn-primary" style="width: 100%;" :disabled="loading">
              {{ loading ? '登录中...' : '登录' }}
            </button>
          </div>
        </van-form>
        
        <div style="text-align: center; margin-top: 20px;">
          <span style="color: #6b7280; font-size: 14px;">还没有账户？</span>
          <router-link to="/register" class="link-text">立即注册</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { showToast } from 'vant'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const form = reactive({
  username: '',
  password: ''
})

const handleLogin = async () => {
  if (!form.username.trim()) {
    showToast('请输入用户名')
    return
  }
  if (!form.password) {
    showToast('请输入密码')
    return
  }
  
  loading.value = true
  const result = await userStore.login(form.username, form.password)
  loading.value = false
  
  if (result.success) {
    showToast('登录成功')
    await userStore.syncServerTime()
    router.push('/')
  } else {
    showToast(result.message)
  }
}
</script>
