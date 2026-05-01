<template>
  <div>
    <van-nav-bar 
      title="数据导入导出" 
      left-text="返回" 
      left-arrow 
      @click-left="$router.back()"
    />
    
    <div style="padding: 16px;">
      <div class="card">
        <h3 style="font-size: 16px; color: #1f2937; margin-bottom: 16px;">数据导出</h3>
        <p style="font-size: 13px; color: #6b7280; margin-bottom: 16px; line-height: 1.6;">
          导出所有账单记录为 JSON 格式文件，可用于备份或迁移到其他设备。
        </p>
        <van-button 
          type="primary" 
          block 
          round 
          :loading="exporting"
          style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border: none;"
          @click="handleExport"
        >
          <van-icon name="download" style="margin-right: 6px;" />
          导出所有账单
        </van-button>
      </div>
      
      <van-divider />
      
      <div class="card">
        <h3 style="font-size: 16px; color: #1f2937; margin-bottom: 16px;">支付宝账单导入</h3>
        <p style="font-size: 13px; color: #6b7280; margin-bottom: 12px; line-height: 1.6;">
          支持导入支付宝导出的 CSV 格式账单。系统会自动识别交易类型、金额和时间。
        </p>
        <div style="background: #f8fafc; border-radius: 8px; padding: 12px; margin-bottom: 16px;">
          <p style="font-size: 12px; color: #64748b; margin: 0; line-height: 1.5;">
            <strong>使用方法：</strong><br/>
            1. 打开支付宝 APP → 我的 → 账单 → 右上角「...」→ 开具交易流水证明<br/>
            2. 选择「用于个人对账」，导出 CSV 文件<br/>
            3. 将文件传输到手机后在此处导入
          </p>
        </div>
        
        <van-uploader 
          v-model="alipayFileList" 
          :max-count="1" 
          accept=".csv"
          :after-read="afterAlipayRead"
          :disabled="importing"
        >
          <van-button 
            block 
            round 
            type="warning"
            :loading="importing"
            :disabled="importing"
          >
            <van-icon name="upload" style="margin-right: 6px;" />
            选择支付宝 CSV 文件
          </van-button>
        </van-uploader>
        
        <div v-if="alipayResult" style="margin-top: 16px;">
          <van-notice-bar 
            :mode="alipayResult.success ? 'closeable' : ''"
            :color="alipayResult.success ? '#10b981' : '#ef4444'"
            :background="alipayResult.success ? '#ecfdf5' : '#fef2f2'"
          >
            {{ alipayResult.message }}
          </van-notice-bar>
        </div>
      </div>
      
      <van-divider />
      
      <div class="card">
        <h3 style="font-size: 16px; color: #1f2937; margin-bottom: 16px;">在线账本导入</h3>
        <p style="font-size: 13px; color: #6b7280; margin-bottom: 16px; line-height: 1.6;">
          导入之前导出的 JSON 格式账单文件，用于恢复数据或从其他设备迁移。
        </p>
        
        <van-uploader 
          v-model="jsonFileList" 
          :max-count="1" 
          accept=".json"
          :after-read="afterJsonRead"
          :disabled="jsonImporting"
        >
          <van-button 
            block 
            round 
            type="success"
            :loading="jsonImporting"
            :disabled="jsonImporting"
          >
            <van-icon name="upload" style="margin-right: 6px;" />
            选择 JSON 备份文件
          </van-button>
        </van-uploader>
        
        <div v-if="jsonResult" style="margin-top: 16px;">
          <van-notice-bar 
            :mode="jsonResult.success ? 'closeable' : ''"
            :color="jsonResult.success ? '#10b981' : '#ef4444'"
            :background="jsonResult.success ? '#ecfdf5' : '#fef2f2'"
          >
            {{ jsonResult.message }}
          </van-notice-bar>
        </div>
      </div>
      
      <van-divider />
      
      <div class="card" style="background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); border: none;">
        <h3 style="font-size: 15px; color: #92400e; margin-bottom: 12px; display: flex; align-items: center;">
          <van-icon name="warning-o" style="margin-right: 6px;" />
          温馨提示
        </h3>
        <ul style="font-size: 13px; color: #78350f; margin: 0; padding-left: 18px; line-height: 1.8;">
          <li>导入数据时会自动跳过重复的记录</li>
          <li>删除的记录无法恢复，请谨慎操作</li>
          <li>建议定期导出数据进行备份</li>
          <li>支付宝账单导入时会自动映射分类</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '@/services/api'
import { showToast, showConfirmDialog } from 'vant'

const exporting = ref(false)
const importing = ref(false)
const jsonImporting = ref(false)

const alipayFileList = ref([])
const jsonFileList = ref([])

const alipayResult = ref(null)
const jsonResult = ref(null)

const handleExport = async () => {
  exporting.value = true
  alipayResult.value = null
  jsonResult.value = null
  
  try {
    const response = await api.get('/bills/export')
    const data = response.data
    
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    
    const link = document.createElement('a')
    link.href = url
    const now = new Date()
    const dateStr = `${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, '0')}${String(now.getDate()).padStart(2, '0')}`
    link.download = `账单备份_${dateStr}.json`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
    
    showToast('导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    showToast(error.response?.data?.error || '导出失败')
  } finally {
    exporting.value = false
  }
}

const afterAlipayRead = async (file) => {
  if (importing.value) return
  
  alipayResult.value = null
  
  if (!file.file.name.endsWith('.csv')) {
    showToast('请选择 CSV 格式文件')
    alipayFileList.value = []
    return
  }
  
  importing.value = true
  
  try {
    const formData = new FormData()
    formData.append('file', file.file)
    
    const response = await api.post('/bills/import/alipay', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    const result = response.data
    alipayResult.value = {
      success: true,
      message: `成功导入 ${result.imported_count} 条记录${result.skipped_count > 0 ? `，跳过 ${result.skipped_count} 条重复/无效记录` : ''}`
    }
    
    showToast(`导入成功，新增 ${result.imported_count} 条记录`)
  } catch (error) {
    console.error('支付宝账单导入失败:', error)
    const errorMsg = error.response?.data?.error || '导入失败'
    alipayResult.value = {
      success: false,
      message: errorMsg
    }
    showToast(errorMsg)
  } finally {
    importing.value = false
    alipayFileList.value = []
  }
}

const afterJsonRead = async (file) => {
  if (jsonImporting.value) return
  
  jsonResult.value = null
  
  if (!file.file.name.endsWith('.json')) {
    showToast('请选择 JSON 格式文件')
    jsonFileList.value = []
    return
  }
  
  jsonImporting.value = true
  
  try {
    const formData = new FormData()
    formData.append('file', file.file)
    
    const response = await api.post('/bills/import', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    const result = response.data
    jsonResult.value = {
      success: true,
      message: `成功导入 ${result.imported_count} 条记录${result.skipped_count > 0 ? `，跳过 ${result.skipped_count} 条重复/无效记录` : ''}`
    }
    
    showToast(`导入成功，新增 ${result.imported_count} 条记录`)
  } catch (error) {
    console.error('JSON导入失败:', error)
    const errorMsg = error.response?.data?.error || '导入失败'
    jsonResult.value = {
      success: false,
      message: errorMsg
    }
    showToast(errorMsg)
  } finally {
    jsonImporting.value = false
    jsonFileList.value = []
  }
}
</script>

<style scoped>
.card {
  background: white;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}
</style>
