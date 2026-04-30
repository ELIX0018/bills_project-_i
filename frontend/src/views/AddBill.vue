<template>
  <div>
    <van-nav-bar title="记账" />
    
    <div style="padding: 16px;">
      <div v-if="budgetCheck.exceeds_budget" class="budget-danger">
        <p>⚠️ 本月已超出预算 ¥{{ Math.abs(budgetCheck.remaining)?.toFixed(2) }}，请谨慎消费！</p>
      </div>
      <div v-else-if="budgetCheck.has_plan && budgetCheck.remaining && budgetCheck.remaining < budgetCheck.budget * 0.2" class="budget-warning">
        <p>⚠️ 本月剩余预算不足 20%，还剩 ¥{{ budgetCheck.remaining?.toFixed(2) }}</p>
      </div>
      
      <div class="card">
        <div class="type-toggle">
          <div 
            class="toggle-item expense" 
            :class="{ active: billForm.is_expense }"
            @click="billForm.is_expense = true; loadCategories()"
          >
            支出
          </div>
          <div 
            class="toggle-item income" 
            :class="{ active: !billForm.is_expense }"
            @click="billForm.is_expense = false; loadCategories()"
          >
            收入
          </div>
        </div>
        
        <div class="amount-input">
          <div 
            v-if="isMobile"
            class="amount-display"
            :class="{ expense: billForm.is_expense, income: !billForm.is_expense }"
            @click="showKeyboard = true"
          >
            ¥{{ billForm.amount || '0.00' }}
          </div>
          <div 
            v-else
            class="amount-input-wrapper"
            :class="{ expense: billForm.is_expense, income: !billForm.is_expense }"
          >
            <span class="currency-symbol">¥</span>
            <input 
              ref="amountInputRef"
              v-model="billForm.amount"
              type="text"
              inputmode="decimal"
              class="amount-input-field"
              placeholder="0.00"
              @input="onAmountInput"
              @keydown="onAmountKeydown"
            />
          </div>
        </div>
        
        <van-number-keyboard
          v-if="isMobile"
          v-model="keyboardValue"
          :show="showKeyboard"
          :extra-key="'.'"
          @blur="showKeyboard = false"
          @input="onKeyboardInput"
          @delete="onKeyboardDelete"
        />
      </div>
      
      <div class="card">
        <div style="margin-bottom: 16px;">
          <h4 style="font-size: 14px; color: #6b7280; margin-bottom: 12px;">选择分类</h4>
          <div style="display: flex; flex-wrap: wrap;">
            <span 
              v-for="category in categories" 
              :key="category.id"
              class="category-tag"
              :class="{ active: billForm.category === category.name }"
              @click="selectCategory(category.name)"
            >
              {{ category.name }}
            </span>
          </div>
        </div>
        
        <van-divider />
        
        <div style="margin-top: 16px;">
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
            <span style="font-size: 14px; color: #6b7280;">添加自定义分类</span>
            <van-icon name="plus" color="#667eea" @click="showAddCategory = true" />
          </div>
        </div>
      </div>
      
      <div class="card">
        <div class="form-group">
          <label>事项备注</label>
          <input 
            v-model="billForm.description" 
            type="text" 
            class="input-field" 
            placeholder="请输入备注（可选）"
          />
        </div>
        
        <div class="form-group">
          <label>记录时间</label>
          <div 
            class="input-field" 
            style="display: flex; align-items: center; justify-content: space-between; cursor: pointer;"
            @click="showCalendar = true"
          >
            <span :style="{ color: currentTime ? '#1f2937' : '#9ca3af' }">
              {{ currentTime || '点击选择时间' }}
            </span>
            <van-icon name="arrow" size="14" color="#9ca3af" />
          </div>
        </div>
        
        <div style="margin-top: 8px; display: flex; justify-content: flex-end;">
          <van-tag 
            type="primary" 
            plain
            size="small"
            style="cursor: pointer;"
            @click="syncTime"
          >
            校准时间
          </van-tag>
        </div>
      </div>
      
      <div style="margin-top: 20px;">
        <button 
          class="btn-primary" 
          style="width: 100%; padding: 16px; font-size: 17px;"
          :disabled="submitting || !billForm.amount || !billForm.category"
          @click="submitBill"
        >
          {{ submitting ? '保存中...' : '保存账单' }}
        </button>
      </div>
    </div>
    
    <van-popup v-model:show="showCalendar" position="bottom" round>
      <van-calendar 
        v-model="selectedDate"
        :min-date="minDate"
        :max-date="maxDate"
        @confirm="onCalendarConfirm"
      />
    </van-popup>
    
    <van-popup v-model:show="showAddCategory" position="bottom" round style="padding: 20px;">
      <h3 style="text-align: center; margin-bottom: 20px; font-size: 18px;">添加自定义分类</h3>
      <div class="form-group">
        <label>分类名称</label>
        <input 
          v-model="newCategoryName" 
          type="text" 
          class="input-field" 
          placeholder="请输入分类名称"
        />
      </div>
      <div style="display: flex; gap: 12px; margin-top: 20px;">
        <button 
          style="flex: 1; padding: 14px; border: 1px solid #e5e7eb; border-radius: 25px; background: white; color: #6b7280; font-size: 16px;"
          @click="showAddCategory = false"
        >
          取消
        </button>
        <button 
          class="btn-primary"
          style="flex: 1;"
          :disabled="!newCategoryName.trim()"
          @click="addCustomCategory"
        >
          添加
        </button>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick } from 'vue'
import { useUserStore } from '@/stores/user'
import api from '@/services/api'
import { showToast } from 'vant'

const userStore = useUserStore()

const showKeyboard = ref(false)
const keyboardValue = ref('')
const showCalendar = ref(false)
const showAddCategory = ref(false)
const newCategoryName = ref('')
const submitting = ref(false)
const amountInputRef = ref(null)

const isMobile = ref(window.innerWidth <= 768 || /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent))

const categories = ref([])
const budgetCheck = ref({
  has_plan: false,
  budget: 0,
  current_expense: 0,
  remaining: null,
  exceeds_budget: false
})

const billForm = reactive({
  amount: '',
  description: '',
  category: '',
  is_expense: true,
  created_at: null
})

const selectedDate = ref(null)
const today = new Date()
const minDate = new Date(today.getFullYear() - 5, 0, 1)
const maxDate = today

const currentTime = computed(() => {
  if (billForm.created_at) {
    return billForm.created_at
  }
  return userStore.formatCurrentTime()
})

const onKeyboardInput = (value) => {
  if (value === '.' && keyboardValue.value.includes('.')) return
  if (keyboardValue.value === '' && value === '0') {
    keyboardValue.value = '0'
    billForm.amount = '0'
    return
  }
  if (keyboardValue.value === '0' && value !== '.') {
    keyboardValue.value = value
    billForm.amount = value
    return
  }
  if (keyboardValue.value.includes('.')) {
    const parts = keyboardValue.value.split('.')
    if (parts[1] && parts[1].length >= 2) return
  }
  keyboardValue.value += value
  billForm.amount = keyboardValue.value
}

const onKeyboardDelete = () => {
  if (keyboardValue.value.length > 0) {
    keyboardValue.value = keyboardValue.value.slice(0, -1)
    billForm.amount = keyboardValue.value
  }
}

const onAmountInput = (e) => {
  let value = e.target.value
  
  value = value.replace(/[^\d.]/g, '')
  
  const dotCount = (value.match(/\./g) || []).length
  if (dotCount > 1) {
    const firstDotIndex = value.indexOf('.')
    value = value.substring(0, firstDotIndex + 1) + value.substring(firstDotIndex + 1).replace(/\./g, '')
  }
  
  if (value.includes('.')) {
    const parts = value.split('.')
    if (parts[1] && parts[1].length > 2) {
      value = parts[0] + '.' + parts[1].substring(0, 2)
    }
  }
  
  billForm.amount = value
  nextTick(() => {
    if (amountInputRef.value) {
      amountInputRef.value.value = value
    }
  })
}

const onAmountKeydown = (e) => {
  if (!/[\d.]|Backspace|Delete|ArrowLeft|ArrowRight|Tab|Enter/.test(e.key)) {
    e.preventDefault()
  }
  
  if (e.key === '.' && billForm.amount.includes('.')) {
    e.preventDefault()
  }
}

const selectCategory = (name) => {
  billForm.category = name
}

const loadCategories = async () => {
  try {
    const response = await api.get('/categories', {
      params: { is_expense: billForm.is_expense }
    })
    categories.value = response.data.categories || []
    if (categories.value.length > 0 && !billForm.category) {
      billForm.category = categories.value[0].name
    }
  } catch (error) {
    console.error('获取分类失败:', error)
    showToast('获取分类失败')
  }
}

const addCustomCategory = async () => {
  if (!newCategoryName.value.trim()) {
    showToast('请输入分类名称')
    return
  }
  
  try {
    const response = await api.post('/categories', {
      name: newCategoryName.value.trim(),
      is_expense: billForm.is_expense
    })
    showToast('分类添加成功')
    newCategoryName.value = ''
    showAddCategory.value = false
    loadCategories()
  } catch (error) {
    showToast(error.response?.data?.error || '添加分类失败')
  }
}

const checkBudget = async () => {
  try {
    const response = await api.get('/plans/check-budget')
    budgetCheck.value = response.data
  } catch (error) {
    console.error('检查预算失败:', error)
  }
}

const syncTime = async () => {
  showToast('正在同步时间...')
  const result = await userStore.syncServerTime()
  if (result.success) {
    showToast('时间同步成功')
    billForm.created_at = null
  } else {
    showToast('时间同步失败，使用本地时间')
  }
}

const onCalendarConfirm = (value) => {
  selectedDate.value = value
  showCalendar.value = false
  
  const now = userStore.getCurrentTime()
  const year = value.getFullYear()
  const month = String(value.getMonth() + 1).padStart(2, '0')
  const day = String(value.getDate()).padStart(2, '0')
  const hours = String(now.getHours()).padStart(2, '0')
  const minutes = String(now.getMinutes()).padStart(2, '0')
  const seconds = String(now.getSeconds()).padStart(2, '0')
  
  billForm.created_at = `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
}

const submitBill = async () => {
  if (!billForm.amount || parseFloat(billForm.amount) <= 0) {
    showToast('请输入有效的金额')
    return
  }
  if (!billForm.category) {
    showToast('请选择分类')
    return
  }
  
  submitting.value = true
  
  try {
    const response = await api.post('/bills', {
      amount: parseFloat(billForm.amount),
      description: billForm.description,
      category: billForm.category,
      is_expense: billForm.is_expense,
      created_at: billForm.created_at || userStore.formatCurrentTime()
    })
    
    showToast('账单保存成功')
    
    billForm.amount = ''
    billForm.description = ''
    keyboardValue.value = ''
    
    checkBudget()
  } catch (error) {
    showToast(error.response?.data?.error || '保存失败')
  } finally {
    submitting.value = false
  }
}

const handleResize = () => {
  isMobile.value = window.innerWidth <= 768 || /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent)
}

onMounted(() => {
  loadCategories()
  checkBudget()
  syncTime()
  window.addEventListener('resize', handleResize)
})
</script>

<style scoped>
.amount-input-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 10px 20px;
  border-radius: 12px;
  transition: all 0.3s ease;
}

.amount-input-wrapper.expense {
  background: rgba(239, 68, 68, 0.05);
  border: 2px solid rgba(239, 68, 68, 0.2);
}

.amount-input-wrapper.income {
  background: rgba(16, 185, 129, 0.05);
  border: 2px solid rgba(16, 185, 129, 0.2);
}

.amount-input-wrapper:focus-within {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.currency-symbol {
  font-size: 36px;
  font-weight: 700;
  margin-right: 8px;
  color: inherit;
}

.amount-input-wrapper.expense .currency-symbol {
  color: #ef4444;
}

.amount-input-wrapper.income .currency-symbol {
  color: #10b981;
}

.amount-input-field {
  font-size: 48px;
  font-weight: 700;
  background: transparent;
  border: none;
  outline: none;
  text-align: center;
  min-width: 150px;
  color: inherit;
}

.amount-input-wrapper.expense .amount-input-field {
  color: #ef4444;
}

.amount-input-wrapper.income .amount-input-field {
  color: #10b981;
}

.amount-input-field::placeholder {
  color: #9ca3af;
  opacity: 0.5;
}

.amount-input-field::-webkit-outer-spin-button,
.amount-input-field::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

.amount-input-field[type=number] {
  -moz-appearance: textfield;
}
</style>
