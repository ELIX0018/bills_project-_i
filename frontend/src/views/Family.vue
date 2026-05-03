<template>
  <div>
    <van-nav-bar title="家庭" />
    
    <div style="padding: 16px;">
      <div v-if="loading" style="text-align: center; padding: 40px;">
        <van-loading type="spinner" color="#667eea" />
        <p style="margin-top: 10px; color: #6b7280;">加载中...</p>
      </div>
      
      <div v-else-if="!family" class="card">
        <h3 style="text-align: center; margin-bottom: 20px; color: #1f2937;">创建或加入家庭</h3>
        
        <van-divider content-position="left">创建家庭</van-divider>
        
        <div class="form-group">
          <label>家庭名称</label>
          <input 
            v-model="createForm.name" 
            type="text" 
            class="input-field" 
            placeholder="请输入家庭名称"
          />
        </div>
        
        <div class="form-group">
          <label>家庭基金 (可选)</label>
          <input 
            v-model="createForm.fund" 
            type="text" 
            class="input-field" 
            placeholder="请输入家庭基金金额"
            inputmode="decimal"
          />
        </div>
        
        <button 
          class="btn-primary" 
          style="width: 100%; margin-top: 8px;"
          :disabled="!createForm.name.trim()"
          @click="createFamily"
        >
          创建家庭
        </button>
        
        <van-divider content-position="left">加入家庭</van-divider>
        
        <div class="form-group">
          <label>家庭码</label>
          <input 
            v-model="joinForm.familyCode" 
            type="text" 
            class="input-field" 
            placeholder="请输入6位家庭码"
            maxlength="6"
          />
        </div>
        
        <button 
          class="btn-primary" 
          style="width: 100%; margin-top: 8px; background: linear-gradient(135deg, #10b981 0%, #059669 100%);"
          :disabled="joinForm.familyCode.length !== 6"
          @click="joinFamily"
        >
          加入家庭
        </button>
      </div>
      
      <div v-else>
        <div class="card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <h3 style="font-size: 18px; color: #1f2937; margin: 0;">{{ family.name }}</h3>
            <van-tag 
              :type="isCreator ? 'primary' : 'warning'" 
              size="medium"
            >
              {{ isCreator ? '创建者' : '成员' }}
            </van-tag>
          </div>
          
          <div style="display: flex; align-items: center; justify-content: space-between; padding: 12px; background: rgba(102, 126, 234, 0.05); border-radius: 8px; margin-bottom: 16px;">
            <span style="font-size: 14px; color: #6b7280;">家庭码</span>
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="font-size: 20px; font-weight: 700; color: #667eea; letter-spacing: 4px;">{{ family.family_code }}</span>
              <van-icon name="copy" color="#667eea" size="18" @click="copyFamilyCode" />
            </div>
          </div>
          
          <div style="display: flex; align-items: center; justify-content: space-between; padding: 12px; background: rgba(16, 185, 129, 0.05); border-radius: 8px; margin-bottom: 16px;">
            <span style="font-size: 14px; color: #6b7280;">家庭基金</span>
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="font-size: 24px; font-weight: 700; color: #10b981;">¥{{ family.family_fund?.toFixed(2) || '0.00' }}</span>
              <van-icon 
                v-if="isCreator" 
                name="edit" 
                color="#667eea" 
                size="16" 
                @click="showFundEdit = true" 
              />
            </div>
          </div>
          
          <van-divider content-position="left">家庭成员 ({{ members.length }})</van-divider>
          
          <div v-if="members.length > 0" style="margin-top: 12px;">
            <div 
              v-for="member in members" 
              :key="member.id"
              style="display: flex; align-items: center; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #f3f4f6;"
            >
              <div style="display: flex; align-items: center; gap: 10px;">
                <div 
                  :style="{
                    width: '36px',
                    height: '36px',
                    borderRadius: '50%',
                    background: member.is_creator ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' : 'linear-gradient(135deg, #9ca3af 0%, #6b7280 100%)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'white',
                    fontSize: '14px',
                    fontWeight: '600'
                  }"
                >
                  {{ member.username.charAt(0).toUpperCase() }}
                </div>
                <span style="font-size: 15px; color: #1f2937; font-weight: 500;">{{ member.username }}</span>
              </div>
              <van-tag v-if="member.is_creator" type="primary" size="small">创建者</van-tag>
            </div>
          </div>
          
          <div style="margin-top: 16px;">
            <button 
              class="btn-danger"
              style="width: 100%; padding: 12px; font-size: 15px;"
              @click="leaveFamily"
            >
              退出家庭
            </button>
          </div>
        </div>
        
        <div class="card" style="margin-top: 16px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <h3 style="font-size: 16px; color: #1f2937; margin: 0;">本月统计</h3>
            <div class="period-toggle">
              <div 
                class="period-item"
                :class="{ active: statsPeriod === 'bills' }"
                @click="statsPeriod = 'bills'"
              >
                账单
              </div>
              <div 
                class="period-item"
                :class="{ active: statsPeriod === 'stats' }"
                @click="statsPeriod = 'stats'"
              >
                统计
              </div>
            </div>
          </div>
          
          <div v-if="statsPeriod === 'stats'">
            <div v-if="statsLoading" style="text-align: center; padding: 20px;">
              <van-loading type="spinner" color="#667eea" />
            </div>
            <div v-else-if="stats">
              <div style="display: flex; margin-bottom: 16px;">
                <div style="flex: 1; text-align: center; padding: 12px; background: rgba(16, 185, 129, 0.05); border-radius: 8px; margin-right: 8px;">
                  <div style="font-size: 20px; font-weight: 700; color: #10b981;">¥{{ stats.total_income?.toFixed(2) || '0.00' }}</div>
                  <div style="font-size: 12px; color: #6b7280; margin-top: 4px;">总收入</div>
                </div>
                <div style="flex: 1; text-align: center; padding: 12px; background: rgba(239, 68, 68, 0.05); border-radius: 8px; margin-left: 8px;">
                  <div style="font-size: 20px; font-weight: 700; color: #ef4444;">¥{{ stats.total_expense?.toFixed(2) || '0.00' }}</div>
                  <div style="font-size: 12px; color: #6b7280; margin-top: 4px;">总支出</div>
                </div>
              </div>
              
              <div style="padding: 12px; background: rgba(102, 126, 234, 0.05); border-radius: 8px; margin-bottom: 16px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                  <span style="font-size: 14px; color: #6b7280;">家庭基金支出</span>
                  <span style="font-size: 16px; font-weight: 600; color: #667eea;">¥{{ stats.total_family_expense?.toFixed(2) || '0.00' }}</span>
                </div>
              </div>
              
              <van-divider content-position="left">成员排行</van-divider>
              
              <div v-if="stats.member_stats && stats.member_stats.length > 0" style="margin-top: 12px;">
                <div 
                  v-for="(memberStat, index) in stats.member_stats" 
                  :key="memberStat.user_id"
                  style="padding: 12px 0; border-bottom: 1px solid #f3f4f6;"
                >
                  <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                      <van-tag 
                        v-if="index === 0" 
                        type="warning" 
                        size="small"
                      >
                        👑 第1
                      </van-tag>
                      <van-tag 
                        v-else-if="index === 1" 
                        type="primary" 
                        size="small"
                        plain
                      >
                        第2
                      </van-tag>
                      <van-tag 
                        v-else-if="index === 2" 
                        type="success" 
                        size="small"
                        plain
                      >
                        第3
                      </van-tag>
                      <span style="font-size: 15px; font-weight: 500; color: #1f2937;">{{ memberStat.username }}</span>
                    </div>
                    <div style="text-align: right;">
                      <div :style="{ color: memberStat.net_expense >= 0 ? '#ef4444' : '#10b981', fontSize: '16px', fontWeight: '600' }">
                        {{ memberStat.net_expense >= 0 ? '净支出' : '净收入' }}: ¥{{ Math.abs(memberStat.net_expense)?.toFixed(2) }}
                      </div>
                    </div>
                  </div>
                  <div style="display: flex; justify-content: space-between; font-size: 12px; color: #9ca3af;">
                    <span>支出: ¥{{ memberStat.total_expense?.toFixed(2) }} | 收入: ¥{{ memberStat.total_income?.toFixed(2) }}</span>
                    <span v-if="stats.total_net_expense > 0 && memberStat.net_expense > 0">占比: {{ memberStat.percentage }}%</span>
                  </div>
                  <div v-if="stats.total_net_expense > 0 && memberStat.net_expense > 0" style="margin-top: 6px;">
                    <div style="height: 6px; background: #f3f4f6; border-radius: 3px; overflow: hidden;">
                      <div 
                        :style="{ 
                          width: memberStat.percentage + '%',
                          background: index === 0 ? 'linear-gradient(90deg, #fbbf24, #f59e0b)' : 'linear-gradient(90deg, #667eea, #764ba2)',
                          height: '100%',
                          borderRadius: '3px'
                        }"
                      ></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <div v-else>
            <div v-if="billsLoading" style="text-align: center; padding: 20px;">
              <van-loading type="spinner" color="#667eea" />
            </div>
            <div v-else-if="familyBills.length === 0" style="text-align: center; padding: 40px 20px;">
              <van-empty description="暂无家庭账单记录" />
            </div>
            <div v-else>
              <van-swipe-cell 
                v-for="bill in familyBills" 
                :key="bill.id"
                :right-width="65"
              >
                <div 
                  style="display: flex; align-items: center; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid #f3f4f6; background: white;"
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
                        background: bill.is_family_expense ? 'rgba(102, 126, 234, 0.1)' : (bill.is_expense ? 'rgba(239, 68, 68, 0.1)' : 'rgba(16, 185, 129, 0.1)'),
                        color: bill.is_family_expense ? '#667eea' : (bill.is_expense ? '#ef4444' : '#10b981')
                      }"
                    >
                      <van-icon :name="bill.is_expense ? 'shopping-cart-o' : 'money-circle-o'" size="20" />
                    </div>
                    <div>
                      <div style="display: flex; align-items: center; gap: 6px;">
                        <span style="font-size: 15px; color: #1f2937; font-weight: 500;">{{ bill.category }}</span>
                        <van-tag v-if="bill.is_family_expense" type="primary" size="mini">家庭支出</van-tag>
                      </div>
                      <div style="font-size: 12px; color: #9ca3af; margin-top: 2px;">
                        {{ bill.username }} · {{ formatTime(bill.created_at) }}
                      </div>
                    </div>
                  </div>
                  <div :class="bill.is_expense ? 'expense-color' : 'income-color'" style="font-size: 16px; font-weight: 600;">
                    {{ bill.is_expense ? '-' : '+' }}¥{{ bill.amount?.toFixed(2) }}
                  </div>
                </div>
              </van-swipe-cell>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <van-popup v-model:show="showFundEdit" position="bottom" round style="padding: 20px;">
      <h3 style="text-align: center; margin-bottom: 20px; font-size: 18px;">修改家庭基金</h3>
      <div class="form-group">
        <label>新的基金金额</label>
        <input 
          v-model="fundEditForm.amount" 
          type="text" 
          class="input-field" 
          placeholder="请输入新的家庭基金金额"
          inputmode="decimal"
        />
      </div>
      <div style="display: flex; gap: 12px; margin-top: 20px;">
        <button 
          style="flex: 1; padding: 14px; border: 1px solid #e5e7eb; border-radius: 25px; background: white; color: #6b7280; font-size: 16px;"
          @click="showFundEdit = false"
        >
          取消
        </button>
        <button 
          class="btn-primary"
          style="flex: 1;"
          :disabled="!fundEditForm.amount || parseFloat(fundEditForm.amount) < 0"
          @click="updateFamilyFund"
        >
          确认
        </button>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import { showToast, showConfirmDialog } from 'vant'

const loading = ref(true)
const family = ref(null)
const isCreator = ref(false)
const members = ref([])

const createForm = ref({
  name: '',
  fund: ''
})

const joinForm = ref({
  familyCode: ''
})

const showFundEdit = ref(false)
const fundEditForm = ref({
  amount: ''
})

const statsPeriod = ref('bills')
const statsLoading = ref(false)
const stats = ref(null)
const billsLoading = ref(false)
const familyBills = ref([])

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${month}-${day} ${hours}:${minutes}`
}

const fetchMyFamily = async () => {
  loading.value = true
  try {
    const response = await api.get('/families/my')
    family.value = response.data.family
    isCreator.value = response.data.is_creator
    members.value = response.data.members || []
    
    if (family.value) {
      fetchFamilyBills()
      fetchFamilyStats()
    }
  } catch (error) {
    console.error('获取家庭信息失败:', error)
    showToast('获取家庭信息失败')
  } finally {
    loading.value = false
  }
}

const createFamily = async () => {
  if (!createForm.value.name.trim()) {
    showToast('请输入家庭名称')
    return
  }
  
  try {
    const data = {
      name: createForm.value.name.trim()
    }
    if (createForm.value.fund && parseFloat(createForm.value.fund) > 0) {
      data.family_fund = parseFloat(createForm.value.fund)
    }
    
    const response = await api.post('/families', data)
    showToast('家庭创建成功')
    createForm.value = { name: '', fund: '' }
    fetchMyFamily()
  } catch (error) {
    console.error('创建家庭失败:', error)
    showToast(error.response?.data?.error || '创建失败')
  }
}

const joinFamily = async () => {
  if (joinForm.value.familyCode.length !== 6) {
    showToast('请输入6位家庭码')
    return
  }
  
  try {
    const response = await api.post('/families/join', {
      family_code: joinForm.value.familyCode
    })
    showToast('加入家庭成功')
    joinForm.value = { familyCode: '' }
    fetchMyFamily()
  } catch (error) {
    console.error('加入家庭失败:', error)
    showToast(error.response?.data?.error || '加入失败')
  }
}

const leaveFamily = async () => {
  try {
    const message = isCreator.value 
      ? '确定要解散家庭吗？这将删除家庭所有数据。' 
      : '确定要退出家庭吗？'
    
    await showConfirmDialog({
      title: '确认操作',
      message: message
    })
    
    await api.post('/families/leave')
    showToast(isCreator.value ? '家庭已解散' : '已退出家庭')
    family.value = null
    members.value = []
    isCreator.value = false
    familyBills.value = []
    stats.value = null
  } catch (error) {
    if (error !== 'cancel') {
      console.error('退出家庭失败:', error)
      showToast(error.response?.data?.error || '操作失败')
    }
  }
}

const copyFamilyCode = () => {
  if (family.value?.family_code) {
    navigator.clipboard.writeText(family.value.family_code).then(() => {
      showToast('家庭码已复制')
    }).catch(() => {
      showToast('复制失败，请手动复制')
    })
  }
}

const updateFamilyFund = async () => {
  if (!fundEditForm.value.amount || parseFloat(fundEditForm.value.amount) < 0) {
    showToast('请输入有效的金额')
    return
  }
  
  try {
    const response = await api.put('/families/fund', {
      family_fund: parseFloat(fundEditForm.value.amount)
    })
    showToast('家庭基金已更新')
    family.value.family_fund = response.data.family_fund
    showFundEdit.value = false
    fundEditForm.value.amount = ''
  } catch (error) {
    console.error('更新家庭基金失败:', error)
    showToast(error.response?.data?.error || '更新失败')
  }
}

const fetchFamilyBills = async () => {
  billsLoading.value = true
  try {
    const response = await api.get('/families/bills', { params: { per_page: 50 } })
    familyBills.value = response.data.bills || []
  } catch (error) {
    console.error('获取家庭账单失败:', error)
  } finally {
    billsLoading.value = false
  }
}

const fetchFamilyStats = async () => {
  statsLoading.value = true
  try {
    const response = await api.get('/families/stats')
    stats.value = response.data
  } catch (error) {
    console.error('获取家庭统计失败:', error)
  } finally {
    statsLoading.value = false
  }
}

onMounted(() => {
  fetchMyFamily()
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
</style>
