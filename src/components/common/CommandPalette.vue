<template>
  <Teleport to="body">
    <Transition name="palette-modal">
      <div v-if="open" class="palette-backdrop" role="presentation" @mousedown.self="close">
        <div class="palette-dialog" role="dialog" aria-modal="true" aria-label="快捷命令面板">
          <div class="palette-input-row">
            <Search :size="16" class="palette-search-icon" aria-hidden="true" />
            <input
              ref="inputRef"
              v-model="query"
              class="palette-input"
              type="text"
              placeholder="输入命令, 页面名称或搜索全站内容..."
              aria-label="输入命令或搜索关键词"
              @keydown="handleInputKeydown"
            />
            <button
              v-if="query"
              class="palette-clear"
              type="button"
              aria-label="清空输入"
              @click="query = ''"
            >
              <X :size="14" />
            </button>
            <kbd class="palette-kbd">Esc</kbd>
          </div>

          <div class="palette-body">
            <div v-if="loadingSuggest" class="palette-status">正在搜索全站内容...</div>

            <div v-if="flatItems.length === 0" class="palette-empty">没有匹配的命令或内容.</div>

            <template v-else>
              <section
                v-for="group in groups"
                :key="group.title"
                class="palette-group"
                :aria-label="group.title"
              >
                <div class="palette-group-title">{{ group.title }}</div>
                <ul class="palette-list" role="listbox">
                  <li
                    v-for="item in group.items"
                    :key="item.id"
                    role="option"
                    :aria-selected="activeIndex === item.index"
                  >
                    <button
                      class="palette-item"
                      :class="{ active: activeIndex === item.index }"
                      type="button"
                      @mouseenter="activeIndex = item.index"
                      @click="execute(item)"
                    >
                      <component
                        :is="item.icon"
                        :size="15"
                        class="palette-item-icon"
                        aria-hidden="true"
                      />
                      <span class="palette-item-copy">
                        <span class="palette-item-label">{{ item.label }}</span>
                        <span v-if="item.description" class="palette-item-desc">
                          {{ item.description }}
                        </span>
                      </span>
                      <span v-if="item.badge" class="palette-item-badge">{{ item.badge }}</span>
                    </button>
                  </li>
                </ul>
              </section>
            </template>
          </div>

          <footer class="palette-foot">
            <span><kbd>↑</kbd> <kbd>↓</kbd> 选择</span>
            <span><kbd>Enter</kbd> 执行</span>
            <span><kbd>Ctrl</kbd>+<kbd>K</kbd> 开关</span>
          </footer>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { Component } from 'vue'
import { useRouter } from 'vue-router'
import {
  Bell,
  Bookmark,
  BookOpen,
  FolderGit2,
  Hash,
  MessageSquareText,
  Moon,
  PenLine,
  Rss,
  Search,
  ShieldCheck,
  Sun,
  UserRound,
  UsersRound,
  X,
} from 'lucide-vue-next'
import { searchApi } from '@/api/search'
import type { SearchSuggestionItem } from '@/api/types'
import { useProjectStore } from '@/stores/projects'
import { useSessionStore } from '@/stores/session'
import { useThemeStore } from '@/stores/theme'

interface PaletteItem {
  id: string
  group: string
  label: string
  description?: string
  badge?: string
  keywords?: string
  icon: Component
  action: () => void
}

interface IndexedPaletteItem extends PaletteItem {
  index: number
}

const router = useRouter()
const sessionStore = useSessionStore()
const projectStore = useProjectStore()
const themeStore = useThemeStore()

const open = ref(false)
const query = ref('')
const activeIndex = ref(0)
const inputRef = ref<HTMLInputElement | null>(null)
const suggestions = ref<SearchSuggestionItem[]>([])
const loadingSuggest = ref(false)
let suggestTimer: number | null = null
let suggestSequence = 0
let lastFocusedElement: HTMLElement | null = null

function openPalette(): void {
  if (open.value) {
    return
  }
  lastFocusedElement = document.activeElement as HTMLElement | null
  open.value = true
  query.value = ''
  suggestions.value = []
  activeIndex.value = 0
  void nextTick(() => {
    inputRef.value?.focus()
  })
}

function close(): void {
  if (!open.value) {
    return
  }
  open.value = false
  clearSuggestTimer()
  void nextTick(() => {
    lastFocusedElement?.focus()
  })
}

function clearSuggestTimer(): void {
  if (suggestTimer !== null) {
    window.clearTimeout(suggestTimer)
    suggestTimer = null
  }
}

function go(path: string): void {
  close()
  void router.push(path)
}

function iconForSuggestion(kind: SearchSuggestionItem['kind']): Component {
  switch (kind) {
    case 'project':
      return FolderGit2
    case 'column':
      return BookOpen
    case 'tag':
      return Hash
    case 'user':
      return UserRound
    default:
      return MessageSquareText
  }
}

function badgeForSuggestion(kind: SearchSuggestionItem['kind']): string {
  switch (kind) {
    case 'project':
      return '项目'
    case 'column':
      return '专栏'
    case 'tag':
      return '标签'
    case 'user':
      return '开发者'
    default:
      return '问题'
  }
}

const baseCommands = computed<PaletteItem[]>(() => {
  const items: PaletteItem[] = []

  if (sessionStore.isAuthenticated) {
    items.push(
      {
        id: 'nav-questions',
        group: '页面导航',
        label: '所有问题',
        description: '浏览社区最新与热门技术问答',
        keywords: 'questions qa 问答 首页',
        icon: MessageSquareText,
        action: () => go('/'),
      },
      {
        id: 'nav-following',
        group: '页面导航',
        label: '关注动态',
        description: '查看关注的开发者与标签更新',
        keywords: 'following feed 关注 动态',
        icon: Rss,
        action: () => go('/following'),
      },
      {
        id: 'nav-bookmarks',
        group: '页面导航',
        label: '我的收藏',
        description: '查看已收藏的技术问题',
        keywords: 'bookmarks saved 收藏 书签',
        icon: Bookmark,
        action: () => go('/bookmarks'),
      },
    )

    if (projectStore.boardEnabled) {
      items.push({
        id: 'nav-projects',
        group: '页面导航',
        label: '项目展示',
        description: '探索校园开源项目与组队招募',
        keywords: 'projects showcase 项目 组队',
        icon: FolderGit2,
        action: () => go('/projects'),
      })
    }

    items.push(
      {
        id: 'nav-columns',
        group: '页面导航',
        label: '专栏',
        description: '学习路径与深度技术文档',
        keywords: 'columns articles 专栏 教程',
        icon: BookOpen,
        action: () => go('/columns'),
      },
      {
        id: 'nav-tags',
        group: '页面导航',
        label: '标签目录',
        description: '按技术栈发现问题',
        keywords: 'tags topics 标签',
        icon: Hash,
        action: () => go('/tags'),
      },
      {
        id: 'nav-users',
        group: '页面导航',
        label: '开发者目录',
        description: '发现活跃的校园开发者',
        keywords: 'users developers 开发者 成员',
        icon: UsersRound,
        action: () => go('/users'),
      },
      {
        id: 'nav-notifications',
        group: '页面导航',
        label: '站内通知',
        description: '查看回答、审核与组队提醒',
        keywords: 'notifications inbox 通知 消息',
        icon: Bell,
        action: () => go('/notifications'),
      },
      {
        id: 'action-ask',
        group: '快捷操作',
        label: '提一个新问题',
        description: '打开 Markdown 提问编辑器',
        keywords: 'ask new question 提问 发帖',
        badge: '新建',
        icon: PenLine,
        action: () => go('/ask'),
      },
      {
        id: 'action-my-projects',
        group: '快捷操作',
        label: '我的项目工作台',
        description: '管理项目发布、开发日志与组队申请',
        keywords: 'my projects workspace 我的项目',
        icon: FolderGit2,
        action: () => go('/my/projects'),
      },
    )

    if (sessionStore.isAdmin) {
      items.push({
        id: 'action-admin',
        group: '快捷操作',
        label: '进入管理后台',
        description: '社区治理、审核与配置',
        keywords: 'admin console 管理 后台',
        badge: '管理员',
        icon: ShieldCheck,
        action: () => go('/admin'),
      })
    }
  } else {
    items.push(
      {
        id: 'nav-welcome',
        group: '页面导航',
        label: '新手指南',
        description: '了解 SWStack 校园开发者社区',
        keywords: 'welcome home 首页 新手',
        icon: MessageSquareText,
        action: () => go('/welcome'),
      },
      {
        id: 'nav-login',
        group: '页面导航',
        label: '登录账号',
        description: '登录参与提问、回答与项目协作',
        keywords: 'login signin 登录',
        icon: UserRound,
        action: () => go('/login'),
      },
    )
  }

  items.push({
    id: 'action-toggle-theme',
    group: '快捷操作',
    label: themeStore.isDark ? '切换到浅色模式' : '切换到深色模式',
    description: '在浅色与深色界面主题间切换',
    keywords: 'theme dark light 主题 深色 浅色 夜间',
    badge: themeStore.isDark ? '浅色' : '深色',
    icon: themeStore.isDark ? Sun : Moon,
    action: () => {
      themeStore.toggleTheme()
      close()
    },
  })

  return items
})

const filteredItems = computed<PaletteItem[]>(() => {
  const keyword = query.value.trim().toLowerCase()
  const matchedCommands = keyword
    ? baseCommands.value.filter((item) => {
        const haystack =
          `${item.label} ${item.description ?? ''} ${item.keywords ?? ''}`.toLowerCase()
        return haystack.includes(keyword)
      })
    : baseCommands.value

  const result: PaletteItem[] = [...matchedCommands]

  if (keyword && sessionStore.isAuthenticated) {
    for (const suggestion of suggestions.value) {
      result.push({
        id: `suggest-${suggestion.kind}-${suggestion.target}`,
        group: '全站搜索建议',
        label: suggestion.label,
        description: suggestion.description,
        badge: badgeForSuggestion(suggestion.kind),
        icon: iconForSuggestion(suggestion.kind),
        action: () => go(suggestion.target),
      })
    }
    result.push({
      id: 'search-all',
      group: '全站搜索',
      label: `搜索 "${query.value.trim()}"`,
      description: '查看问题、项目、专栏、标签与开发者的全部匹配结果',
      badge: 'Enter',
      icon: Search,
      action: () => {
        const q = query.value.trim()
        close()
        void router.push({ name: 'search', query: { q } })
      },
    })
  }

  return result
})

const flatItems = computed<IndexedPaletteItem[]>(() =>
  filteredItems.value.map((item, index) => ({ ...item, index })),
)

const groups = computed(() => {
  const map = new Map<string, IndexedPaletteItem[]>()
  for (const item of flatItems.value) {
    const bucket = map.get(item.group) ?? []
    bucket.push(item)
    map.set(item.group, bucket)
  }
  return Array.from(map.entries()).map(([title, items]) => ({ title, items }))
})

watch(query, (value) => {
  activeIndex.value = 0
  clearSuggestTimer()
  const keyword = value.trim()
  if (!open.value || !keyword || !sessionStore.isAuthenticated) {
    suggestions.value = []
    loadingSuggest.value = false
    return
  }

  const seq = ++suggestSequence
  loadingSuggest.value = true
  suggestTimer = window.setTimeout(() => {
    void searchApi
      .suggest(keyword, 6)
      .then((res) => {
        if (seq === suggestSequence && open.value) {
          suggestions.value = res.items
        }
      })
      .catch(() => {
        if (seq === suggestSequence) {
          suggestions.value = []
        }
      })
      .finally(() => {
        if (seq === suggestSequence) {
          loadingSuggest.value = false
        }
      })
  }, 160)
})

watch(flatItems, (items) => {
  if (activeIndex.value >= items.length) {
    activeIndex.value = 0
  }
})

function execute(item: PaletteItem): void {
  item.action()
}

function handleInputKeydown(event: KeyboardEvent): void {
  if (event.key === 'Escape') {
    event.preventDefault()
    close()
    return
  }
  if (event.key === 'ArrowDown') {
    event.preventDefault()
    if (flatItems.value.length > 0) {
      activeIndex.value = (activeIndex.value + 1) % flatItems.value.length
    }
    return
  }
  if (event.key === 'ArrowUp') {
    event.preventDefault()
    if (flatItems.value.length > 0) {
      activeIndex.value = (activeIndex.value - 1 + flatItems.value.length) % flatItems.value.length
    }
    return
  }
  if (event.key === 'Enter') {
    event.preventDefault()
    const target = flatItems.value[activeIndex.value]
    if (target) {
      execute(target)
    }
  }
}

function handleGlobalKeydown(event: KeyboardEvent): void {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault()
    if (open.value) {
      close()
    } else {
      openPalette()
    }
  }
}

function handleCustomOpen(): void {
  openPalette()
}

onMounted(() => {
  window.addEventListener('keydown', handleGlobalKeydown)
  window.addEventListener('swstack:open-command-palette', handleCustomOpen)
})

onBeforeUnmount(() => {
  clearSuggestTimer()
  window.removeEventListener('keydown', handleGlobalKeydown)
  window.removeEventListener('swstack:open-command-palette', handleCustomOpen)
})
</script>

<style scoped>
.palette-backdrop {
  position: fixed;
  inset: 0;
  z-index: 120;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 12vh 16px 24px;
  background: rgba(10, 14, 20, 0.56);
  backdrop-filter: blur(2px);
}

.palette-dialog {
  width: min(100%, 580px);
  overflow: hidden;
  border: 1px solid var(--border-strong);
  border-radius: 6px;
  background: var(--surface);
  box-shadow: 0 20px 48px rgba(0, 0, 0, 0.28);
}

.palette-input-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 14px;
  border-bottom: 1px solid var(--border);
}

.palette-search-icon {
  flex: 0 0 auto;
  color: var(--text-faint);
}

.palette-input {
  width: 100%;
  min-width: 0;
  border: 0;
  outline: 0;
  background: transparent;
  color: var(--text);
  font-size: 14px;
}

.palette-input::placeholder {
  color: var(--text-faint);
}

.palette-clear {
  display: inline-flex;
  width: 24px;
  height: 24px;
  align-items: center;
  justify-content: center;
  border: 0;
  border-radius: 3px;
  background: transparent;
  color: var(--text-muted);
}

.palette-clear:hover {
  background: var(--surface-muted);
  color: var(--text);
}

.palette-kbd {
  flex: 0 0 auto;
  padding: 2px 6px;
  border: 1px solid var(--border);
  border-radius: 3px;
  background: var(--surface-subtle);
  color: var(--text-muted);
  font-family: var(--font-mono);
  font-size: 10px;
}

.palette-body {
  max-height: min(60vh, 420px);
  overflow-y: auto;
  padding: 6px;
}

.palette-status,
.palette-empty {
  padding: 16px 12px;
  color: var(--text-muted);
  font-size: 12.5px;
  text-align: center;
}

.palette-group + .palette-group {
  margin-top: 6px;
  padding-top: 6px;
  border-top: 1px solid var(--border);
}

.palette-group-title {
  padding: 4px 10px 5px;
  color: var(--text-faint);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.03em;
}

.palette-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.palette-item {
  display: flex;
  width: 100%;
  min-height: 38px;
  align-items: center;
  gap: 10px;
  padding: 7px 10px;
  border: 0;
  border-radius: 4px;
  background: transparent;
  color: var(--text);
  text-align: left;
}

.palette-item.active {
  background: var(--brand-soft);
}

.palette-item-icon {
  flex: 0 0 auto;
  color: var(--text-muted);
}

.palette-item.active .palette-item-icon {
  color: var(--brand-hover);
}

.palette-item-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 1px;
}

.palette-item-label {
  overflow: hidden;
  color: var(--text);
  font-size: 13px;
  font-weight: 500;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.palette-item-desc {
  overflow: hidden;
  color: var(--text-muted);
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.palette-item-badge {
  flex: 0 0 auto;
  padding: 2px 6px;
  border: 1px solid var(--border);
  border-radius: 3px;
  background: var(--surface-subtle);
  color: var(--text-muted);
  font-size: 10.5px;
}

.palette-foot {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 8px 14px;
  border-top: 1px solid var(--border);
  background: var(--surface-subtle);
  color: var(--text-faint);
  font-size: 11px;
}

.palette-foot kbd {
  padding: 1px 5px;
  border: 1px solid var(--border);
  border-radius: 3px;
  background: var(--surface);
  color: var(--text-muted);
  font-family: var(--font-mono);
  font-size: 10px;
}

.palette-modal-enter-active,
.palette-modal-leave-active {
  transition: opacity 140ms ease;
}

.palette-modal-enter-active .palette-dialog,
.palette-modal-leave-active .palette-dialog {
  transition:
    opacity 140ms ease,
    transform 160ms cubic-bezier(0.2, 0.85, 0.25, 1);
}

.palette-modal-enter-from,
.palette-modal-leave-to {
  opacity: 0;
}

.palette-modal-enter-from .palette-dialog,
.palette-modal-leave-to .palette-dialog {
  opacity: 0;
  transform: translateY(-8px) scale(0.97);
}
</style>
