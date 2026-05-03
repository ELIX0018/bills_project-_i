<template>
  <div class="app-container">
    <router-view />
    <van-tabbar v-if="isLoggedIn" v-model="activeTab" route>
      <van-tabbar-item to="/" name="home">
        <template #icon="{ active }">
          <van-icon :name="active ? 'home-o' : 'home'" />
        </template>
        首页
      </van-tabbar-item>
      <van-tabbar-item to="/family" name="family">
        <template #icon="{ active }">
          <van-icon :name="active ? 'friends-o' : 'friends'" />
        </template>
        家庭
      </van-tabbar-item>
      <van-tabbar-item to="/add" name="add">
        <template #icon>
          <van-icon name="plus" />
        </template>
        记账
      </van-tabbar-item>
      <van-tabbar-item to="/wheel" name="wheel">
        <template #icon>
          <van-icon name="apps-o" />
        </template>
        转盘
      </van-tabbar-item>
      <van-tabbar-item to="/profile" name="profile">
        <template #icon="{ active }">
          <van-icon :name="active ? 'user-o' : 'user'" />
        </template>
        我的
      </van-tabbar-item>
    </van-tabbar>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isLoggedIn = computed(() => userStore.isLoggedIn)

const activeTab = computed({
  get() {
    const path = route.path
    if (path === '/') return 'home'
    if (path === '/family') return 'family'
    if (path === '/add') return 'add'
    if (path === '/wheel') return 'wheel'
    if (path === '/profile') return 'profile'
    return 'home'
  },
  set(val) {
    // 使用 route 控制
  }
})
</script>

<style lang="less" scoped>
.app-container {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding-bottom: 60px;
  box-sizing: border-box;
}

:deep(.van-tabbar-item__icon) {
  font-size: 22px;
  margin-bottom: 2px;
}
</style>
