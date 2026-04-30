<template>
  <div>
    <van-nav-bar title="首页" />
    
    <div style="padding: 16px;">
      <div v-if="stats" class="card">
        <div style="display: flex; margin-bottom: 20px;">
          <div class="stat-card" style="flex: 1;">
            <div class="stat-value expense-color">¥{{ stats.total_expense?.toFixed(2) || '0.00' }}</div>
            <div class="stat-label">本月支出</div>
          </div>
          <div style="width: 1px; background: #e5e7eb;"></div>
          <div class="stat-card" style="flex: 1;">
            <div class="stat-value income-color">¥{{ stats.total_income?.toFixed(2) || '0.00' }}</div>
            <div class="stat-label">本月收入</div>
          </div>
        </div>
        
        <div v-if="stats.budget > 0" style="margin-top: 16px;">
          <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
            <span style="font-size: 14px; color: #6b7280;">预算进度</span>
            <span style="font-size: 14px; color: #374151;">
              ¥{{ stats.total_expense?.toFixed(2) || '0.00' }} / ¥{{ stats.budget?.toFixed(2) || '0.00' }}
            </span>
          </div>
          <div style="height: 8px; background: #f3f4f6; border-radius: 4px; overflow: hidden;">
            <div 
              :style="{ 
                width: Math.min((stats.total_expense / stats.budget) * 100, 100) + '%',
                background: stats.exceeds_budget ? 'linear-gradient(90deg, #ef4444, #f87171)' : 'linear-gradient(90deg, #667eea, #764ba2)',
                height: '100%',
                borderRadius: '4px',
                transition: 'width 0.3s ease'
              }"
            ></div>
          </div>
        </div>
        
        <div v-if="stats.exceeds_budget" class="budget-danger" style="margin-top: 16px;">
          <p>⚠️ 警告：本月已超出预算 ¥{{ Math.abs(stats.remaining)?.toFixed(2) }}</p>
        </div>
        <div v-else-if="stats.budget > 0 && stats.remaining && stats.remaining < stats.budget * 0.2" class="budget-warning" style="margin-top: 16px;">
          <p>⚠️ 提醒：本月剩余预算不足 20%，还剩 ¥{{ stats.remaining?.toFixed(2) }}</p>
        </div>
      </div>
      
      <div class="card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
          <h3 style="font-size: 16px; color: #1f2937;">最近账单</h3>
          <span v-if="bills.length > 0" style="font-size: 13px; color: #667eea; cursor: pointer;" @click="showAllBills = !showAllBills">
            {{ showAllBills ? '收起' : '查看全部' }}
          </span>
        </div>
        
        <div v-if="loading" style="text-align: center; padding: 20px;">
          <van-loading type="spinner" color="#667eea" />
          <p style="margin-top: 10px; color: #6b7280; font-size: 14px;">加载中...</p>
        </div>
        
        <div v-else-if="bills.length === 0" style="text-align: center; padding: 40px 20px;">
          <van-empty description="暂无账单记录" />
          <van-button 
            type="primary" 
            round 
            style="margin-top: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border: none;"
            @click="$router.push('/add')"
          >
            记一笔
          </van-button>
        </div>
        
        <div v-else>
          <div 
            v-for="bill in displayBills" 
            :key="bill.id"
            style="display: flex; align-items: center; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #f3f4f6;"
          >
            <div style="display: flex; align-items: center; flex: 1;">
              <div 
                :style="{
                  width: '40px',
                  height: '40px',
                  borderRadius: '50%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  marginRight: '12px',
                  background: bill.is_expense ? 'rgba(239, 68, 68, 0.1)' : 'rgba(16, 185, 129, 0.1)',
                  color: bill.is_expense ? '#ef4444' : '#10b981'
                }"
              >
                <van-icon :name="bill.is_expense ? 'shopping-cart-o' : 'money-circle-o'" size="20" />
              </div>
              <div>
                <div style="font-size: 15px; color: #1f2937; font-weight: 500;">{{ bill.category }}</div>
                <div style="font-size: 12px; color: #9ca3af; margin-top: 2px;">
                  {{ bill.description || '无备注' }} · {{ formatTime(bill.created_at) }}
                </div>
              </div>
            </div>
            <div style="text-align: right;">
              <div :class="bill.is_expense ? 'expense-color' : 'income-color'" style="font-size: 16px; font-weight: 600;">
                {{ bill.is_expense ? '-' : '+' }}¥{{ bill.amount?.toFixed(2) }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '@/services/api'
import { showToast, showConfirmDialog } from 'vant'

const loading = ref(false)
const stats = ref(null)
const bills = ref([])
const showAllBills = ref(false)

const displayBills = computed(() => {
  if (showAllBills.value) {
    return bills.value
  }
  return bills.value.slice(0, 5)
})

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${month}-${day} ${hours}:${minutes}`
}

const fetchStats = async () => {
  try {
    const response = await api.get('/bills/stats')
    stats.value = response.data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const fetchBills = async () => {
  loading.value = true
  try {
    const response = await api.get('/bills', { params: { per_page: 50 } })
    bills.value = response.data.bills || []
  } catch (error) {
    console.error('获取账单列表失败:', error)
    showToast('获取账单列表失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchStats()
  fetchBills()
})
</script>
