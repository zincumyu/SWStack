import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { nextTick } from 'vue'
import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import CommandPalette from '@/components/common/CommandPalette.vue'
import { useThemeStore } from '@/stores/theme'

describe('theme store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    window.localStorage.clear()
    document.body.dataset.theme = ''
    document.documentElement.dataset.theme = ''
  })

  it('toggles between light and dark themes and persists to localStorage', () => {
    const store = useThemeStore()
    store.init()
    expect(store.canToggle).toBe(true)
    expect(store.theme).toBe('light')
    expect(document.body.dataset.theme).toBe('light')

    expect(store.toggleTheme()).toBe(true)
    expect(store.theme).toBe('dark')
    expect(store.isDark).toBe(true)
    expect(document.body.dataset.theme).toBe('dark')
    expect(document.documentElement.dataset.theme).toBe('dark')
    expect(window.localStorage.getItem('swstack-theme')).toBe('dark')

    expect(store.toggleTheme()).toBe(true)
    expect(store.theme).toBe('light')
    expect(window.localStorage.getItem('swstack-theme')).toBe('light')
  })

  it('restores saved dark theme on init', () => {
    window.localStorage.setItem('swstack-theme', 'dark')
    const store = useThemeStore()
    store.init()
    expect(store.theme).toBe('dark')
    expect(document.body.dataset.theme).toBe('dark')
  })
})

describe('CommandPalette', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    window.localStorage.clear()
  })

  it('opens on Ctrl+K, executes theme toggle, and closes on Escape', async () => {
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [
        { path: '/', name: 'questions', component: { template: '<div />' } },
        { path: '/welcome', name: 'welcome', component: { template: '<div />' } },
        { path: '/login', name: 'login', component: { template: '<div />' } },
        { path: '/search', name: 'search', component: { template: '<div />' } },
      ],
    })
    await router.push('/welcome')
    await router.isReady()

    const wrapper = mount(CommandPalette, {
      attachTo: document.body,
      global: {
        plugins: [router],
      },
    })

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true }))
    await nextTick()

    const input = document.body.querySelector<HTMLInputElement>('.palette-input')
    expect(input).not.toBeNull()

    input!.value = '深色'
    input!.dispatchEvent(new Event('input'))
    await nextTick()

    const item = document.body.querySelector<HTMLButtonElement>('.palette-item')
    expect(item?.textContent).toContain('切换到深色模式')
    item?.click()
    await nextTick()

    expect(useThemeStore().theme).toBe('dark')
    expect(document.body.querySelector('.palette-dialog')).toBeNull()

    window.dispatchEvent(new CustomEvent('swstack:open-command-palette'))
    await nextTick()
    expect(document.body.querySelector('.palette-dialog')).not.toBeNull()

    const reopenedInput = document.body.querySelector<HTMLInputElement>('.palette-input')
    reopenedInput?.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))
    await nextTick()
    expect(document.body.querySelector('.palette-dialog')).toBeNull()

    wrapper.unmount()
    vi.restoreAllMocks()
  })
})
