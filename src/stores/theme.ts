import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

export type ThemeName = 'light' | 'dark'

const STORAGE_KEY = 'swstack-theme'
const supportedThemes: ThemeName[] = ['light', 'dark']

function detectSystemTheme(): ThemeName {
  try {
    if (
      typeof window !== 'undefined' &&
      typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-color-scheme: dark)').matches
    ) {
      return 'dark'
    }
  } catch {
    return 'light'
  }
  return 'light'
}

export const useThemeStore = defineStore('theme', () => {
  const theme = ref<ThemeName>('light')
  const isDark = computed(() => theme.value === 'dark')
  const canToggle = computed(() => supportedThemes.length > 1)

  function applyTheme(next: ThemeName, persist = true): boolean {
    if (!supportedThemes.includes(next)) {
      return false
    }
    theme.value = next
    document.body.dataset.theme = next
    document.documentElement.dataset.theme = next
    if (!persist) {
      return true
    }
    try {
      window.localStorage.setItem(STORAGE_KEY, next)
    } catch {
      return true
    }
    return true
  }

  function init(): void {
    let saved: string | null = null
    try {
      saved = window.localStorage.getItem(STORAGE_KEY)
    } catch {
      saved = null
    }
    if (saved === 'dark' || saved === 'light') {
      applyTheme(saved, false)
      return
    }
    applyTheme(detectSystemTheme(), false)
  }

  function toggleTheme(): boolean {
    const next: ThemeName = theme.value === 'light' ? 'dark' : 'light'
    return applyTheme(next, true)
  }

  return {
    theme,
    isDark,
    canToggle,
    init,
    applyTheme,
    toggleTheme,
  }
})
