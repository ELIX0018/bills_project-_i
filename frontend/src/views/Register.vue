<template>
  <div class="page-container">
    <div style="margin-top: 60px;">
      <div class="page-header">
        <h1>生活记账</h1>
        <p>注册新账户开始记账</p>
      </div>
      
      <div class="card">
        <h3 style="text-align: center; margin-bottom: 24px; color: #1f2937;">注册账户</h3>
        
        <van-form @submit="handleRegister">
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
          
          <div class="form-group">
            <label>确认密码</label>
            <input 
              v-model="form.confirmPassword" 
              type="password" 
              class="input-field" 
              placeholder="请再次输入密码"
              required
            />
          </div>
          
          <div style="margin-top: 30px;">
            <button type="submit" class="btn-primary" style="width: 100%;" :disabled="loading">
              {{ loading ? '注册中...' : '注册' }}
            </button>
          </div>
        </van-form>
        
        <div style="text-align: center; margin-top: 20px;">
          <span style="color: #6b7280; font-size: 14px;">已有账户？</span>
          <router-link to="/login" class="link-text">立即登录</router-link>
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
  password: '',
  confirmPassword: ''
})

const handleRegister = async () => {
  if (!form.username.trim()) {
    showToast('请输入用户名')
    return
  }
  if (form.username.length < 3) {
    showToast('用户名至少3个字符')
    return
  }
  if (!form.password) {
    showToast('请输入密码')
    return
  }
  if (form.password.length < 6) {
    showToast('密码至少6位')
    return
  }
  if (form.password !== form.confirmPassword) {
    showToast('两次输入的密码不一致')
    return
  }
  
  loading.value = true
  const result = await userStore.register(form.username, form.password)
  loading.value = false
  
  if (result.success) {
    showToast('注册成功，请登录')
    router.push('/login')
  } else {
    showToast(result.message)
  }
}
</script>
