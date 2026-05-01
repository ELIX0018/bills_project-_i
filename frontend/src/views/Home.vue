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
          <h3 style="font-size: 16px; color: #1f2937;">收支趋势</h3>
          <div class="period-toggle">
            <div 
              class="period-item"
              :class="{ active: chartPeriod === 'week' }"
              @click="chartPeriod = 'week'; fetchDailyStats()"
            >
              本周
            </div>
            <div 
              class="period-item"
              :class="{ active: chartPeriod === 'month' }"
              @click="chartPeriod = 'month'; fetchDailyStats()"
            >
              本月
            </div>
          </div>
        </div>
        
        <div class="chart-container" ref="chartRef"></div>
        
        <div style="display: flex; justify-content: center; gap: 20px; margin-top: 12px;">
          <div style="display: flex; align-items: center; gap: 6px;">
            <div style="width: 12px; height: 12px; background: #ef4444; border-radius: 2px;"></div>
            <span style="font-size: 12px; color: #6b7280;">支出</span>
          </div>
          <div style="display: flex; align-items: center; gap: 6px;">
            <div style="width: 12px; height: 12px; background: #10b981; border-radius: 2px;"></div>
            <span style="font-size: 12px; color: #6b7280;">收入</span>
          </div>
        </div>
      </div>
      
      <div class="card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
          <div style="display: flex; align-items: center; gap: 8px;">
            <h3 style="font-size: 16px; color: #1f2937; margin: 0;">最近账单</h3>
            <van-tag size="small" type="primary" plain style="font-size: 11px;">点击/左滑可删除</van-tag>
          </div>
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
          <van-swipe-cell 
            v-for="bill in displayBills" 
            :key="bill.id"
            :right-width="65"
          >
            <div 
              style="display: flex; align-items: center; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #f3f4f6; background: white; cursor: pointer;"
              @click="showBillActions(bill)"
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
              <div style="text-align: right; display: flex; align-items: center; gap: 8px;">
                <van-icon name="ellipsis" size="16" color="#c9ccd4" />
                <div :class="bill.is_expense ? 'expense-color' : 'income-color'" style="font-size: 16px; font-weight: 600;">
                  {{ bill.is_expense ? '-' : '+' }}¥{{ bill.amount?.toFixed(2) }}
                </div>
              </div>
            </div>
            <template #right>
              <van-button 
                square 
                text="删除" 
                type="danger" 
                style="height: 100%;"
                @click="handleDeleteBill(bill)"
              />
            </template>
          </van-swipe-cell>
        </div>
        
        <van-action-sheet 
          v-model:show="showActions" 
          :actions="actions" 
          cancel-text="取消"
          @select="onActionSelect"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import api from '@/services/api'
import { showToast, showConfirmDialog } from 'vant'

const loading = ref(false)
const stats = ref(null)
const bills = ref([])
const showAllBills = ref(false)
const chartPeriod = ref('week')
const chartRef = ref(null)
let chartInstance = null

const showActions = ref(false)
const selectedBill = ref(null)
const actions = ref([
  { name: '删除', color: '#ee0a24' }
])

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

const showBillActions = (bill) => {
  selectedBill.value = bill
  showActions.value = true
}

const onActionSelect = (action, index) => {
  if (index === 0 && selectedBill.value) {
    handleDeleteBill(selectedBill.value)
  }
}

const fetchStats = async () => {
  try {
    const response = await api.get('/bills/stats')
    stats.value = response.data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const fetchDailyStats = async () => {
  try {
    const params = { period: chartPeriod.value }
    if (chartPeriod.value === 'month') {
      const now = new Date()
      params.year = now.getFullYear()
      params.month = now.getMonth() + 1
    }
    const response = await api.get('/bills/daily-stats', { params })
    updateChart(response.data.data || [])
  } catch (error) {
    console.error('获取每日统计失败:', error)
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

const handleDeleteBill = async (bill) => {
  try {
    showActions.value = false
    await showConfirmDialog({
      title: '确认删除',
      message: `确定要删除这笔 ${bill.is_expense ? '支出' : '收入'} 记录吗？\n金额: ¥${bill.amount.toFixed(2)}`
    })
    
    await api.delete(`/bills/${bill.id}`)
    showToast('删除成功')
    
    bills.value = bills.value.filter(b => b.id !== bill.id)
    fetchStats()
    fetchDailyStats()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除账单失败:', error)
      showToast(error.response?.data?.error || '删除失败')
    }
  }
}

const initChart = () => {
  if (!chartRef.value) return
  chartInstance = echarts.init(chartRef.value)
  
  const handleResize = () => {
    chartInstance?.resize()
  }
  window.addEventListener('resize', handleResize)
  
  chartInstance.setOption({
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e5e7eb',
      borderWidth: 1,
      textStyle: {
        color: '#374151'
      },
      formatter: (params) => {
        let result = `<div style="font-weight: 600; margin-bottom: 8px;">${params[0].name}</div>`
        params.forEach(item => {
          const color = item.seriesName === '支出' ? '#ef4444' : '#10b981'
          result += `<div style="display: flex; justify-content: space-between; gap: 20px;">
            <span>${item.marker} ${item.seriesName}</span>
            <span style="font-weight: 600; color: ${color};">¥${item.value.toFixed(2)}</span>
          </div>`
        })
        return result
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: [],
      axisLabel: {
        fontSize: 11,
        color: '#6b7280'
      },
      axisLine: {
        lineStyle: {
          color: '#e5e7eb'
        }
      },
      axisTick: {
        show: false
      }
    },
    yAxis: {
      type: 'value',
      splitLine: {
        lineStyle: {
          color: '#f3f4f6',
          type: 'dashed'
        }
      },
      axisLabel: {
        fontSize: 10,
        color: '#9ca3af',
        formatter: (value) => {
          if (value >= 10000) {
            return (value / 10000).toFixed(1) + 'w'
          }
          return value
        }
      },
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      }
    },
    series: [
      {
        name: '支出',
        type: 'bar',
        barWidth: '30%',
        data: [],
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#fca5a5' },
            { offset: 1, color: '#ef4444' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      },
      {
        name: '收入',
        type: 'bar',
        barWidth: '30%',
        data: [],
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#6ee7b7' },
            { offset: 1, color: '#10b981' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }
    ]
  })
}

const updateChart = (data) => {
  if (!chartInstance) return
  
  const labels = data.map(item => item.label)
  const expenses = data.map(item => item.expense)
  const incomes = data.map(item => item.income)
  
  chartInstance.setOption({
    xAxis: {
      data: labels
    },
    series: [
      {
        name: '支出',
        data: expenses
      },
      {
        name: '收入',
        data: incomes
      }
    ]
  })
}

watch(chartPeriod, () => {
  nextTick(() => {
    chartInstance?.resize()
  })
})

onMounted(() => {
  fetchStats()
  fetchDailyStats()
  fetchBills()
  nextTick(() => {
    initChart()
  })
})

onUnmounted(() => {
  chartInstance?.dispose()
})
</script>

<style scoped>
.period-toggle {
  display: flex;
  background: #f3f4f6;
  border-radius: 20px;
  padding: 3px;
}

.period-item {
  padding: 6px 16px;
  font-size: 13px;
  color: #6b7280;
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.period-item.active {
  background: white;
  color: #667eea;
  font-weight: 500;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chart-container {
  width: 100%;
  height: 220px;
}
</style>
