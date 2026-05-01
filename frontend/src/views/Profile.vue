<template>
  <div>
    <van-nav-bar title="我的" />
    
    <div style="padding: 16px;">
      <div class="card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
        <div style="display: flex; align-items: center; padding: 10px 0;">
          <div style="width: 60px; height: 60px; border-radius: 50%; background: rgba(255,255,255,0.2); display: flex; align-items: center; justify-content: center; margin-right: 16px;">
            <van-icon name="user-o" color="white" size="30" />
          </div>
          <div>
            <div style="color: white; font-size: 18px; font-weight: 600;">{{ userStore.userInfo.username || '用户' }}</div>
            <div style="color: rgba(255,255,255,0.7); font-size: 13px; margin-top: 4px;">欢迎回来</div>
          </div>
        </div>
      </div>
      
      <div class="card">
        <van-cell-group inset>
          <van-cell 
            title="月度计划" 
            is-link 
            @click="$router.push('/plan')"
          >
            <template #icon>
              <van-icon name="chart-trending-o" size="20" color="#667eea" />
            </template>
          </van-cell>
          <van-cell 
            title="数据导入导出" 
            is-link 
            @click="$router.push('/import-export')"
          >
            <template #icon>
              <van-icon name="upgrade" size="20" color="#667eea" />
            </template>
          </van-cell>
          <van-cell 
            title="校准时间" 
            is-link 
            @click="syncTime"
          >
            <template #icon>
              <van-icon name="clock-o" size="20" color="#667eea" />
            </template>
            <template #right-icon>
              <span style="font-size: 12px; color: #9ca3af; margin-right: 8px;">
                {{ timeOffsetStatus }}
              </span>
            </template>
          </van-cell>
          <van-cell 
            title="关于" 
            is-link 
            @click="showAbout = true"
          >
            <template #icon>
              <van-icon name="info-o" size="20" color="#667eea" />
            </template>
          </van-cell>
        </van-cell-group>
      </div>
      
      <div style="margin-top: 40px; text-align: center;">
        <button 
          style="width: 100%; padding: 14px; border: 1px solid #ef4444; border-radius: 25px; background: white; color: #ef4444; font-size: 16px; font-weight: 500;"
          @click="handleLogout"
        >
          退出登录
        </button>
      </div>
    </div>
    
    <van-popup v-model:show="showAbout" round style="width: 85%; max-width: 360px; padding: 24px;">
      <div style="text-align: center;">
        <div style="width: 60px; height: 60px; margin: 0 auto 16px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 16px; display: flex; align-items: center; justify-content: center;">
          <van-icon name="notes-o" color="white" size="32" />
        </div>
        <h3 style="font-size: 18px; color: #1f2937; margin-bottom: 8px;">生活记账</h3>
        <p style="font-size: 13px; color: #6b7280; margin-bottom: 20px;">版本 1.0.0</p>
        <p style="font-size: 13px; color: #9ca3af; line-height: 1.6;">
          一款简洁易用的生活记账工具<br/>
          支持记录收入支出、设置月度计划<br/>
          还有有趣的"今天吃什么"转盘小工具
        </p>
        <van-button 
          type="primary" 
          round 
          style="margin-top: 24px; width: 100%; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border: none;"
          @click="showAbout = false"
        >
          知道了
        </van-button>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { showToast, showConfirmDialog } from 'vant'

const router = useRouter()
const userStore = useUserStore()

const showAbout = ref(false)

const timeOffsetStatus = computed(() => {
  if (userStore.serverTimeOffset === 0) {
    return '未同步'
  }
  return Math.abs(userStore.serverTimeOffset) < 1000 ? '已同步' : '已同步'
})

const syncTime = async () => {
  showToast('正在同步时间...')
  const result = await userStore.syncServerTime()
  if (result.success) {
    showToast('时间同步成功')
  } else {
    showToast('时间同步失败')
  }
}

const handleLogout = async () => {
  try {
    await showConfirmDialog({
      title: '提示',
      message: '确定要退出登录吗？'
    })
    userStore.logout()
    router.push('/login')
  } catch {
    // 用户取消
  }
}

onMounted(() => {
  syncTime()
})
</script>
