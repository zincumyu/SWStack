import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import { setUnauthorizedHandler } from './api/http'
import { useFollowStore } from './stores/follows'
import { useNotificationStore } from './stores/notifications'
import { useSessionStore } from './stores/session'
import { useThemeStore } from './stores/theme'
import { useToastStore } from './stores/toast'
import './assets/styles/base.css'

const app = createApp(App)
const pinia = createPinia()

useThemeStore(pinia).init()

setUnauthorizedHandler(() => {
  const sessionStore = useSessionStore(pinia)
  if (!sessionStore.expire()) {
    return
  }
  useNotificationStore(pinia).clear()
  useFollowStore(pinia).reset()
  useToastStore(pinia).info('登录状态已过期, 请重新登录')
  const current = router.currentRoute.value
  if (current.name !== 'login') {
    void router.push({
      name: 'login',
      query: current.fullPath && current.fullPath !== '/' ? { redirect: current.fullPath } : {},
    })
  }
})

app.use(pinia)
app.use(router)
app.mount('#app')
