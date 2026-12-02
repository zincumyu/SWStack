import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { authApi } from '@/api/auth'
import { ApiError } from '@/api/errors'
import type { AuthUser, LoginInput } from '@/api/types'
import { getErrorMessage } from '@/utils/errors'

export const useSessionStore = defineStore('session', () => {
  const user = ref<AuthUser | null>(null)
  const loading = ref(false)
  const initialized = ref(false)
  const error = ref<string | null>(null)
  let pending: Promise<void> | null = null

  const isAuthenticated = computed(() => Boolean(user.value))
  const isAdmin = computed(() => user.value?.role === 'admin')
  const canWriteColumns = computed(() =>
    Boolean(user.value && (user.value.role === 'admin' || user.value.canWriteColumns)),
  )

  /**
   * 加载当前会话.
   *
   * 只有成功或明确未登录 (401) 时才把 `initialized` 置为 true.
   * 网络错误或 5xx 会保留可重试状态, 下次 `load()` 重新请求,
   * 避免一次失败就把整个应用永久锁在未登录状态.
   */
  function load(): Promise<void> {
    if (initialized.value) {
      return Promise.resolve()
    }
    if (pending) {
      return pending
    }

    loading.value = true
    error.value = null
    pending = authApi
      .me()
      .then((result) => {
        user.value = result
        initialized.value = true
      })
      .catch((cause) => {
        if (cause instanceof ApiError && cause.status === 401) {
          user.value = null
          error.value = null
          initialized.value = true
          return
        }
        user.value = null
        error.value = getErrorMessage(cause)
      })
      .finally(() => {
        loading.value = false
        pending = null
      })

    return pending
  }

  async function login(input: LoginInput): Promise<AuthUser> {
    if (pending) {
      await pending
    }
    loading.value = true
    error.value = null
    try {
      const result = await authApi.login(input)
      user.value = result.user
      initialized.value = true
      return result.user
    } catch (cause) {
      error.value = getErrorMessage(cause)
      throw cause
    } finally {
      loading.value = false
    }
  }

  async function logout(): Promise<void> {
    loading.value = true
    try {
      await authApi.logout()
    } finally {
      user.value = null
      error.value = null
      initialized.value = true
      loading.value = false
    }
  }

  function expire(): boolean {
    if (!user.value) {
      return false
    }
    user.value = null
    error.value = null
    initialized.value = true
    loading.value = false
    return true
  }

  return {
    user,
    loading,
    initialized,
    error,
    isAuthenticated,
    isAdmin,
    canWriteColumns,
    load,
    login,
    logout,
    expire,
  }
})
