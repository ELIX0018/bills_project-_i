<template>
  <div>
    <van-nav-bar title="月度计划" left-arrow @click-left="$router.back()" />
    
    <div style="padding: 16px;">
      <div class="card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
          <h3 style="font-size: 16px; color: #1f2937;">选择月份</h3>
          <van-button 
            type="primary" 
            plain 
            size="small"
            @click="showMonthPicker = true"
          >
            {{ currentYear }}年{{ currentMonth }}月
          </van-button>
        </div>
        
        <van-divider />
        
        <div style="margin-top: 20px;">
          <div class="form-group">
            <label>月度预算（元）</label>
            <input 
              v-model.number="budgetAmount" 
              type="number" 
              class="input-field" 
              placeholder="请输入本月预算金额"
              min="0"
              step="0.01"
            />
          </div>
          
          <div v-if="stats" style="margin-top: 20px;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 8px;">
              <span style="font-size: 14px; color: #6b7280;">预算使用情况</span>
              <span style="font-size: 14px; color: #374151;">
                ¥{{ stats.total_expense?.toFixed(2) || '0.00' }} / ¥{{ budgetAmount || '0.00' }}
              </span>
            </div>
            <div style="height: 10px; background: #f3f4f6; border-radius: 5px; overflow: hidden;">
              <div 
                :style="{ 
                  width: Math.min(getProgressPercentage(), 100) + '%',
                  background: stats.exceeds_budget ? 'linear-gradient(90deg, #ef4444, #f87171)' : 'linear-gradient(90deg, #667eea, #764ba2)',
                  height: '100%',
                  borderRadius: '5px',
                  transition: 'width 0.3s ease'
                }"
              ></div>
            </div>
            <div style="display: flex; justify-content: space-between; margin-top: 8px;">
              <span style="font-size: 12px; color: #9ca3af;">
                剩余: 
                <span :class="stats.exceeds_budget ? 'expense-color' : 'income-color'" style="font-weight: 600;">
                  ¥{{ (budgetAmount - (stats.total_expense || 0))?.toFixed(2) }}
                </span>
              </span>
              <span style="font-size: 12px; color: #9ca3af;">
                {{ getProgressPercentage().toFixed(1) }}%
              </span>
            </div>
          </div>
          
          <div v-if="stats && stats.exceeds_budget" class="budget-danger" style="margin-top: 16px;">
            <p>⚠️ 本月已超出预算 ¥{{ Math.abs(budgetAmount - stats.total_expense)?.toFixed(2) }}</p>
          </div>
          <div v-else-if="budgetAmount > 0 && stats && stats.remaining && stats.remaining < budgetAmount * 0.2 && !stats.exceeds_budget" class="budget-warning" style="margin-top: 16px;">
            <p>⚠️ 本月剩余预算不足 20%</p>
          </div>
        </div>
        
        <div style="margin-top: 30px;">
          <button 
            class="btn-primary" 
            style="width: 100%; padding: 14px; font-size: 16px;"
            :disabled="saving || budgetAmount == null || budgetAmount < 0"
            @click="savePlan"
          >
            {{ saving ? '保存中...' : '保存计划' }}
          </button>
        </div>
      </div>
      
      <div class="card" style="margin-top: 16px;">
        <h3 style="font-size: 16px; color: #1f2937; margin-bottom: 16px;">分类统计</h3>
        <div v-if="!stats || Object.keys(stats.category_stats || {}).length === 0" style="text-align: center; padding: 20px;">
          <van-empty description="暂无统计数据" />
        </div>
        <div v-else>
          <div 
            v-for="(value, category) in stats.category_stats" 
            :key="category"
            style="margin-bottom: 12px;"
          >
            <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
              <span style="font-size: 14px; color: #374151;">{{ category }}</span>
              <span style="font-size: 14px; font-weight: 500;" :class="value.expense > 0 ? 'expense-color' : 'income-color'">
                ¥{{ (value.expense > 0 ? value.expense : value.income)?.toFixed(2) }}
              </span>
            </div>
            <div style="height: 6px; background: #f3f4f6; border-radius: 3px; overflow: hidden;">
              <div 
                :style="{ 
                  width: getCategoryPercentage(value.expense + value.income) + '%',
                  background: value.expense > 0 ? 'linear-gradient(90deg, #ef4444, #f87171)' : 'linear-gradient(90deg, #10b981, #34d399)',
                  height: '100%',
                  borderRadius: '3px'
                }"
              ></div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <van-popup v-model:show="showMonthPicker" position="bottom">
      <van-picker
        :columns="monthColumns"
        title="选择月份"
        @confirm="onMonthConfirm"
        @cancel="showMonthPicker = false"
      />
    </van-popup>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '@/services/api'
import { showToast } from 'vant'

const router = useRouter()

const now = new Date()
const currentYear = ref(now.getFullYear())
const currentMonth = ref(now.getMonth() + 1)
const budgetAmount = ref(0)
const saving = ref(false)
const stats = ref(null)
const showMonthPicker = ref(false)

const monthColumns = computed(() => {
  const years = []
  for (let y = now.getFullYear() - 5; y <= now.getFullYear() + 1; y++) {
    for (let m = 1; m <= 12; m++) {
      years.push({ text: `${y}年${m}月`, value: { year: y, month: m } })
    }
  }
  return [
    {
      values: years,
      defaultIndex: years.findIndex(item => 
        item.value.year === currentYear.value && item.value.month === currentMonth.value
      )
    }
  ]
})

const getProgressPercentage = () => {
  if (!budgetAmount.value || budgetAmount.value === 0) return 0
  const total = stats.value?.total_expense || 0
  return (total / budgetAmount.value) * 100
}

const getCategoryPercentage = (amount) => {
  const total = stats.value?.total_expense || stats.value?.total_income || 1
  return Math.min((amount / total) * 100, 100)
}

const onMonthConfirm = (value) => {
  const selected = value[0].value
  currentYear.value = selected.year
  currentMonth.value = selected.month
  showMonthPicker.value = false
  loadPlan()
  loadStats()
}

const loadPlan = async () => {
  try {
    const response = await api.get('/plans', {
      params: { year: currentYear.value, month: currentMonth.value }
    })
    if (response.data.budget !== undefined) {
      budgetAmount.value = response.data.budget
    } else {
      budgetAmount.value = 0
    }
  } catch (error) {
    console.error('获取计划失败:', error)
    budgetAmount.value = 0
  }
}

const loadStats = async () => {
  try {
    const response = await api.get('/bills/stats', {
      params: { year: currentYear.value, month: currentMonth.value }
    })
    stats.value = response.data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const savePlan = async () => {
  if (budgetAmount.value == null || budgetAmount.value < 0) {
    showToast('请输入有效的预算金额')
    return
  }
  
  saving.value = true
  try {
    await api.post('/plans', {
      year: currentYear.value,
      month: currentMonth.value,
      budget: parseFloat(budgetAmount.value)
    })
    showToast('计划保存成功')
    loadStats()
  } catch (error) {
    showToast(error.response?.data?.error || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadPlan()
  loadStats()
})
</script>
