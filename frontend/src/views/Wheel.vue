<template>
  <div>
    <van-nav-bar title="今天吃什么" />
    
    <div class="wheel-container">
      <div class="wheel-wrapper">
        <div class="wheel-pointer"></div>
        <svg 
          class="wheel-svg" 
          viewBox="0 0 300 300"
          :style="{ transform: `rotate(${rotation}deg)` }"
        >
          <circle cx="150" cy="150" r="140" :fill="getColor(0)" />
          
          <path
            v-for="(option, index) in displayOptions"
            :key="index"
            :d="getArcPath(index, displayOptions.length)"
            :fill="getColor(index)"
            stroke="white"
            stroke-width="2"
          />
          
          <text
            v-for="(option, index) in displayOptions"
            :key="'text-' + index"
            :transform="getTextTransform(index, displayOptions.length)"
            text-anchor="middle"
            font-size="14"
            font-weight="500"
            fill="white"
          >
            <tspan x="85" dy="0">{{ option.split('').join('\n') }}</tspan>
          </text>
        </svg>
        <div class="wheel-center" @click="startSpin" :style="{ cursor: spinning ? 'not-allowed' : 'pointer' }">
          {{ spinning ? '...' : '开始' }}
        </div>
      </div>
      
      <div style="margin-top: 20px; text-align: center;">
        <button 
          class="btn-primary"
          :disabled="spinning || displayOptions.length < 2"
          @click="startSpin"
          style="padding: 14px 50px; font-size: 17px;"
        >
          {{ spinning ? '转动中...' : spinCount > 1 ? `转动 ${spinCount} 次` : '开始抽奖' }}
        </button>
        <p v-if="displayOptions.length < 2" style="margin-top: 10px; color: #9ca3af; font-size: 14px;">
          请至少添加2个选项
        </p>
      </div>
    </div>
    
    <div style="padding: 16px;">
      <div class="card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
          <h3 style="font-size: 16px; color: #1f2937;">转动设置</h3>
        </div>
        
        <div style="margin-bottom: 20px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
            <span style="font-size: 14px; color: #374151; font-weight: 500;">转动次数</span>
            <span style="font-size: 14px; color: #667eea; font-weight: 600;">{{ spinCount }} 次</span>
          </div>
          
          <div style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px;">
            <div 
              v-for="num in [1, 2, 3, 5, 10]" 
              :key="num"
              class="count-btn"
              :class="{ active: spinCount === num }"
              @click="spinCount = num"
            >
              {{ num }}
            </div>
          </div>
          
          <div style="display: flex; align-items: center; justify-content: center; gap: 16px;">
            <button 
              class="stepper-btn"
              :disabled="spinCount <= 1"
              @click="spinCount = Math.max(1, spinCount - 1)"
            >
              <van-icon name="minus" size="16" />
            </button>
            <div class="stepper-value">
              <input 
                v-model.number="spinCount" 
                type="number"
                :min="1"
                :max="10"
                @input="onSpinCountInput"
              />
            </div>
            <button 
              class="stepper-btn"
              :disabled="spinCount >= 10"
              @click="spinCount = Math.min(10, spinCount + 1)"
            >
              <van-icon name="plus" size="16" />
            </button>
          </div>
        </div>
        
        <div v-if="spinCount > 1">
          <van-cell-group inset>
            <van-cell title="允许重复结果" value-align="right">
              <template #right-icon>
                <van-switch 
                  v-model="allowDuplicate" 
                  active-color="#667eea"
                />
              </template>
            </van-cell>
          </van-cell-group>
          <p v-if="!allowDuplicate && displayOptions.length < spinCount" style="margin-top: 10px; font-size: 12px; color: #f59e0b;">
            ⚠️ 当前选项数量({{ displayOptions.length }})少于转动次数({{ spinCount }})，将自动允许重复
          </p>
        </div>
      </div>
      
      <div class="card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
          <h3 style="font-size: 16px; color: #1f2937;">选项设置</h3>
          <van-icon name="plus" color="#667eea" size="20" @click="showAddOption = true" />
        </div>
        
        <div v-if="options.length === 0" style="text-align: center; padding: 20px;">
          <van-empty description="暂无选项，点击右上角添加" />
        </div>
        
        <div v-else>
          <div 
            v-for="(option, index) in options" 
            :key="index"
            class="option-item"
          >
            <div class="option-text" style="font-size: 15px; color: #374151;">
              {{ index + 1 }}. {{ option }}
            </div>
            <div class="option-actions">
              <van-icon name="minus" color="#ef4444" size="18" @click="removeOption(index)" />
            </div>
          </div>
        </div>
        
        <van-divider />
        
        <div style="display: flex; justify-content: flex-end;">
          <van-tag 
            type="primary" 
            plain
            size="small"
            style="cursor: pointer;"
            @click="resetOptions"
          >
            恢复默认
          </van-tag>
        </div>
      </div>
    </div>
    
    <van-popup v-model:show="showAddOption" position="bottom" round style="padding: 20px;">
      <h3 style="text-align: center; margin-bottom: 20px; font-size: 18px;">添加选项</h3>
      <div class="form-group">
        <label>选项名称</label>
        <input 
          v-model="newOption" 
          type="text" 
          class="input-field" 
          placeholder="如：火锅、烧烤、日料..."
          @keyup.enter="addOption"
        />
      </div>
      <div style="display: flex; gap: 12px; margin-top: 20px;">
        <button 
          style="flex: 1; padding: 14px; border: 1px solid #e5e7eb; border-radius: 25px; background: white; color: #6b7280; font-size: 16px;"
          @click="showAddOption = false"
        >
          取消
        </button>
        <button 
          class="btn-primary"
          style="flex: 1;"
          :disabled="!newOption.trim()"
          @click="addOption"
        >
          添加
        </button>
      </div>
    </van-popup>
    
    <van-popup v-model:show="showResult" round style="width: 85%; max-width: 360px;">
      <div class="result-popup">
        <div class="result-icon">{{ spinResults.length > 1 ? '🎊' : '🎉' }}</div>
        <div class="result-title">
          {{ spinResults.length > 1 ? `转动 ${spinResults.length} 次结果` : '今天吃什么' }}
        </div>
        <div v-if="spinResults.length === 1" class="result-text">
          {{ spinResults[0] }}
        </div>
        <div v-else class="multi-result-list">
          <div 
            v-for="(result, index) in spinResults" 
            :key="index"
            class="multi-result-item"
          >
            <span class="result-index">第{{ index + 1 }}次</span>
            <span class="result-value">{{ result }}</span>
          </div>
        </div>
        <button class="btn-primary" style="padding: 12px 40px; margin-top: 20px;" @click="showResult = false">
          确定
        </button>
      </div>
    </van-popup>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { showToast } from 'vant'

const DEFAULT_OPTIONS = ['火锅', '烧烤', '日料', '中餐', '西餐', '快餐', '麻辣烫', '奶茶']

const options = ref([])
const newOption = ref('')
const showAddOption = ref(false)
const rotation = ref(0)
const spinning = ref(false)
const showResult = ref(false)
const spinResults = ref([])
const spinCount = ref(1)
const allowDuplicate = ref(false)

const colors = [
  '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4',
  '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F',
  '#BB8FCE', '#85C1E9', '#F8C471', '#82E0AA'
]

const displayOptions = computed(() => {
  if (options.value.length === 0) {
    return DEFAULT_OPTIONS
  }
  return options.value
})

const getColor = (index) => {
  return colors[index % colors.length]
}

const getArcPath = (index, total) => {
  const anglePerOption = 360 / total
  const startAngle = index * anglePerOption - 90
  const endAngle = (index + 1) * anglePerOption - 90
  
  const startRadians = (startAngle * Math.PI) / 180
  const endRadians = (endAngle * Math.PI) / 180
  
  const x1 = 150 + 140 * Math.cos(startRadians)
  const y1 = 150 + 140 * Math.sin(startRadians)
  const x2 = 150 + 140 * Math.cos(endRadians)
  const y2 = 150 + 140 * Math.sin(endRadians)
  
  const largeArcFlag = anglePerOption > 180 ? 1 : 0
  
  return `M 150 150 L ${x1} ${y1} A 140 140 0 ${largeArcFlag} 1 ${x2} ${y2} Z`
}

const getTextTransform = (index, total) => {
  const anglePerOption = 360 / total
  const midAngle = index * anglePerOption + anglePerOption / 2
  const radians = ((midAngle - 90) * Math.PI) / 180
  const textRadius = 85
  
  const x = 150 + textRadius * Math.cos(radians)
  const y = 150 + textRadius * Math.sin(radians)
  
  return `rotate(${midAngle} ${x} ${y}) translate(${x} ${y})`
}

const addOption = () => {
  if (!newOption.value.trim()) {
    showToast('请输入选项名称')
    return
  }
  if (options.value.includes(newOption.value.trim())) {
    showToast('该选项已存在')
    return
  }
  if (options.value.length >= 12) {
    showToast('最多只能添加12个选项')
    return
  }
  
  options.value.push(newOption.value.trim())
  newOption.value = ''
  showAddOption.value = false
  saveOptions()
}

const removeOption = (index) => {
  options.value.splice(index, 1)
  saveOptions()
}

const resetOptions = () => {
  options.value = []
  localStorage.removeItem('wheel_options')
  showToast('已恢复默认选项')
}

const saveOptions = () => {
  localStorage.setItem('wheel_options', JSON.stringify(options.value))
}

const loadOptions = () => {
  const saved = localStorage.getItem('wheel_options')
  if (saved) {
    options.value = JSON.parse(saved)
  }
}

const onSpinCountInput = (e) => {
  let value = parseInt(e.target.value)
  if (isNaN(value) || value < 1) {
    spinCount.value = 1
  } else if (value > 10) {
    spinCount.value = 10
  } else {
    spinCount.value = value
  }
}

const getRandomIndex = (usedIndices, totalOptions, canDuplicate) => {
  if (canDuplicate || usedIndices.length === 0) {
    return Math.floor(Math.random() * totalOptions)
  }
  
  let available = []
  for (let i = 0; i < totalOptions; i++) {
    if (!usedIndices.includes(i)) {
      available.push(i)
    }
  }
  
  if (available.length === 0) {
    return Math.floor(Math.random() * totalOptions)
  }
  
  return available[Math.floor(Math.random() * available.length)]
}

const startSpin = () => {
  if (spinning.value) return
  if (displayOptions.value.length < 2) {
    showToast('请至少添加2个选项')
    return
  }
  
  spinning.value = true
  spinResults.value = []
  
  const usedIndices = []
  const canDuplicate = allowDuplicate.value || displayOptions.value.length < spinCount.value
  
  let currentRotation = rotation.value
  const totalSpins = spinCount.value
  let completedSpins = 0
  
  const spinOnce = () => {
    const targetIndex = getRandomIndex(usedIndices, displayOptions.value.length, canDuplicate)
    
    if (!canDuplicate && !usedIndices.includes(targetIndex)) {
      usedIndices.push(targetIndex)
    }
    
    const anglePerOption = 360 / displayOptions.value.length
    
    const fullRotations = 3 + Math.floor(Math.random() * 2)
    const targetAngle = fullRotations * 360 + (displayOptions.value.length - 1 - targetIndex) * anglePerOption + anglePerOption / 2
    
    const startRotation = currentRotation % 360
    const totalRotation = startRotation + targetAngle + (360 - (startRotation % 360))
    
    const duration = completedSpins === totalSpins - 1 ? 3000 : 1500
    const startTime = Date.now()
    const startVal = currentRotation
    const changeVal = totalRotation - startVal
    
    const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3)
    
    const animate = () => {
      const elapsed = Date.now() - startTime
      const progress = Math.min(elapsed / duration, 1)
      const easedProgress = easeOutCubic(progress)
      
      currentRotation = startVal + changeVal * easedProgress
      rotation.value = currentRotation
      
      if (progress < 1) {
        requestAnimationFrame(animate)
      } else {
        const correctedIndex = (targetIndex - 1 + displayOptions.value.length) % displayOptions.value.length
        spinResults.value.push(displayOptions.value[correctedIndex])
        
        completedSpins++
        
        if (completedSpins < totalSpins) {
          setTimeout(() => {
            spinOnce()
          }, 300)
        } else {
          spinning.value = false
          showResult.value = true
        }
      }
    }
    
    animate()
  }
  
  spinOnce()
}

onMounted(() => {
  loadOptions()
})
</script>

<style scoped>
.count-btn {
  padding: 8px 20px;
  background: #f3f4f6;
  border: 2px solid #e5e7eb;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  cursor: pointer;
  transition: all 0.2s ease;
}

.count-btn:hover {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.count-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

.stepper-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: 2px solid #e5e7eb;
  background: white;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
  color: #6b7280;
}

.stepper-btn:hover:not(:disabled) {
  border-color: #667eea;
  color: #667eea;
}

.stepper-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.stepper-value {
  min-width: 60px;
  text-align: center;
}

.stepper-value input {
  width: 100%;
  text-align: center;
  font-size: 24px;
  font-weight: 700;
  color: #667eea;
  border: none;
  outline: none;
  background: transparent;
  padding: 4px 8px;
  border-radius: 8px;
  transition: all 0.2s ease;
}

.stepper-value input:hover,
.stepper-value input:focus {
  background: rgba(102, 126, 234, 0.05);
}

.stepper-value input::-webkit-outer-spin-button,
.stepper-value input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

.stepper-value input[type=number] {
  -moz-appearance: textfield;
}

.multi-result-list {
  width: 100%;
  max-height: 200px;
  overflow-y: auto;
}

.multi-result-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  margin: 8px 0;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
  border-radius: 12px;
  border: 1px solid rgba(102, 126, 234, 0.2);
}

.result-index {
  font-size: 13px;
  color: #6b7280;
  font-weight: 500;
}

.result-value {
  font-size: 18px;
  font-weight: 700;
  color: #667eea;
}
</style>
