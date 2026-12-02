<template>
  <header class="site-header">
    <div class="header-inner page-container">
      <RouterLink class="brand" :to="brandTarget" aria-label="SWStack 首页">
        <span class="brand-mark" aria-hidden="true">
          <Code2 :size="19" :stroke-width="2.2" />
        </span>
        <span class="brand-name">SWStack</span>
      </RouterLink>

      <button
        v-if="sessionStore.isAuthenticated"
        ref="mobileMenuButtonRef"
        class="icon-button mobile-menu-button"
        type="button"
        aria-label="打开导航菜单"
        aria-controls="mobile-nav-drawer"
        :aria-expanded="mobileMenuOpen"
        @click.stop="toggleMobileMenu"
      >
        <X v-if="mobileMenuOpen" :size="18" />
        <Menu v-else :size="18" />
      </button>

      <nav class="primary-nav" aria-label="主导航">
        <template v-if="sessionStore.isAuthenticated">
          <RouterLink class="nav-link" :class="{ active: questionsActive }" to="/">问答</RouterLink>
          <RouterLink
            v-if="projectStore.boardEnabled"
            class="nav-link"
            :class="{ active: projectsActive }"
            to="/projects"
          >
            项目
          </RouterLink>
          <RouterLink class="nav-link" :class="{ active: columnsActive }" to="/columns">
            专栏
          </RouterLink>
          <RouterLink class="nav-link" :class="{ active: tagsActive }" to="/tags">标签</RouterLink>
          <RouterLink class="nav-link" :class="{ active: usersActive }" to="/users"
            >开发者</RouterLink
          >
        </template>
        <RouterLink
          v-else
          class="nav-link"
          :class="{ active: route.name === 'welcome' }"
          to="/welcome"
        >
          新手指南
        </RouterLink>
      </nav>

      <SearchBox
        v-if="sessionStore.isAuthenticated"
        ref="searchBox"
        v-model="searchDraft"
        class="header-search"
        variant="header"
        placeholder="搜索问题, 项目, 开发者"
        aria-label="全站搜索"
        :show-submit="false"
        :show-shortcut="true"
        @submit="submitSearch"
      />

      <div class="header-actions">
        <button
          class="icon-button palette-trigger"
          type="button"
          aria-label="打开快捷命令面板 (Ctrl+K)"
          title="快捷命令面板 (Ctrl+K)"
          @click="openCommandPalette"
        >
          <Command :size="16" />
        </button>

        <button
          v-if="themeStore.canToggle"
          class="icon-button theme-toggle"
          type="button"
          :aria-label="themeStore.isDark ? '切换到浅色模式' : '切换到深色模式'"
          :title="themeStore.isDark ? '切换到浅色模式' : '切换到深色模式'"
          @click="themeStore.toggleTheme()"
        >
          <Transition name="theme-icon" mode="out-in">
            <Sun v-if="themeStore.isDark" key="sun" :size="17" />
            <Moon v-else key="moon" :size="17" />
          </Transition>
        </button>

        <RouterLink
          v-if="sessionStore.isAuthenticated"
          class="icon-button notification-button"
          :to="{ name: 'notifications' }"
          :aria-label="notificationAria"
          :title="notificationAria"
        >
          <Bell :size="18" />
          <span v-if="notificationStore.unread > 0" class="notification-count" aria-hidden="true">
            {{ notificationBadge }}
          </span>
        </RouterLink>

        <RouterLink
          v-if="sessionStore.isAuthenticated && projectStore.boardEnabled"
          class="icon-button mobile-project-link"
          to="/projects"
          aria-label="项目展示"
          title="项目展示"
        >
          <FolderGit2 :size="18" />
        </RouterLink>

        <RouterLink
          v-if="sessionStore.isAuthenticated"
          class="icon-button mobile-column-link"
          to="/columns"
          aria-label="专栏"
          title="专栏"
        >
          <BookOpen :size="18" />
        </RouterLink>

        <RouterLink
          v-if="sessionStore.isAuthenticated"
          class="btn btn-primary ask-button"
          :to="askTarget"
          aria-label="提问"
        >
          <PenLine :size="15" />
          <span class="ask-label">提问</span>
        </RouterLink>

        <div v-if="sessionStore.user" ref="profileMenuRef" class="profile-menu">
          <button
            class="profile-trigger"
            type="button"
            aria-haspopup="menu"
            :aria-expanded="profileMenuOpen"
            aria-label="账号菜单"
            @click.stop="profileMenuOpen = !profileMenuOpen"
          >
            <UserAvatar :user="sessionStore.user" :size="27" />
            <span class="profile-copy">
              <span class="profile-name">{{ sessionStore.user.name }}</span>
              <span class="profile-reputation">{{
                formatCompact(sessionStore.user.reputation)
              }}</span>
            </span>
            <ChevronDown :size="13" class="profile-chevron" :class="{ rotated: profileMenuOpen }" />
          </button>

          <Transition name="menu-pop">
            <div v-if="profileMenuOpen" class="profile-dropdown" role="menu">
              <div class="profile-dropdown-head">
                <span class="dropdown-name">{{ sessionStore.user.name }}</span>
                <span class="dropdown-handle">@{{ sessionStore.user.handle }}</span>
                <span class="dropdown-role" :class="{ admin: sessionStore.isAdmin }">
                  {{ sessionStore.isAdmin ? '管理员' : '社区成员' }}
                </span>
              </div>

              <RouterLink
                class="profile-menu-item"
                role="menuitem"
                :to="{ name: 'user-profile', params: { handle: sessionStore.user.handle } }"
                @click="closeProfileMenu"
              >
                <UserRound :size="14" />
                个人主页
              </RouterLink>
              <RouterLink
                class="profile-menu-item"
                role="menuitem"
                :to="{ name: 'following' }"
                @click="closeProfileMenu"
              >
                <Rss :size="14" />
                关注动态
              </RouterLink>
              <RouterLink
                class="profile-menu-item"
                role="menuitem"
                :to="{ name: 'bookmarks' }"
                @click="closeProfileMenu"
              >
                <Bookmark :size="14" />
                我的收藏
              </RouterLink>
              <RouterLink
                class="profile-menu-item"
                role="menuitem"
                :to="{ name: 'my-projects' }"
                @click="closeProfileMenu"
              >
                <FolderGit2 :size="14" />
                我的项目
              </RouterLink>
              <RouterLink
                v-if="sessionStore.canWriteColumns && !sessionStore.isAdmin"
                class="profile-menu-item"
                role="menuitem"
                :to="{ name: 'my-columns' }"
                @click="closeProfileMenu"
              >
                <BookOpen :size="14" />
                我的专栏
              </RouterLink>
              <RouterLink
                v-if="sessionStore.isAdmin"
                class="profile-menu-item"
                role="menuitem"
                :to="{ name: 'admin-dashboard' }"
                @click="closeProfileMenu"
              >
                <ShieldCheck :size="14" />
                管理后台
              </RouterLink>
              <RouterLink
                class="profile-menu-item"
                role="menuitem"
                :to="{ name: 'notifications' }"
                @click="closeProfileMenu"
              >
                <Bell :size="14" />
                通知
                <span v-if="notificationStore.unread > 0" class="menu-unread" aria-hidden="true">
                  {{ notificationBadge }}
                </span>
              </RouterLink>
              <div class="profile-menu-divider" role="separator" />
              <button
                class="profile-menu-item signout-button"
                type="button"
                role="menuitem"
                @click="signOut"
              >
                <LogOut :size="14" />
                退出登录
              </button>
            </div>
          </Transition>
        </div>
        <span
          v-else-if="sessionStore.loading && !sessionStore.initialized"
          class="profile-skeleton skeleton"
          aria-hidden="true"
        />
        <RouterLink
          v-else-if="route.name !== 'login'"
          class="btn btn-secondary login-button"
          :to="loginTarget"
        >
          <LogIn :size="14" />
          <span>登录</span>
        </RouterLink>
      </div>
    </div>

    <Transition name="drawer-slide">
      <div
        v-if="mobileMenuOpen && sessionStore.isAuthenticated"
        id="mobile-nav-drawer"
        ref="mobileMenuRef"
        class="mobile-nav-drawer"
        role="navigation"
        aria-label="移动端主导航"
      >
        <div class="page-container mobile-nav-inner">
          <RouterLink
            class="mobile-nav-link"
            :class="{ active: questionsActive }"
            to="/"
            @click="closeMobileMenu()"
          >
            <MessageSquareText :size="15" />
            问答
          </RouterLink>
          <RouterLink
            class="mobile-nav-link"
            :class="{ active: route.name === 'following' }"
            :to="{ name: 'following' }"
            @click="closeMobileMenu()"
          >
            <Rss :size="15" />
            关注动态
          </RouterLink>
          <RouterLink
            class="mobile-nav-link"
            :class="{ active: route.name === 'bookmarks' }"
            :to="{ name: 'bookmarks' }"
            @click="closeMobileMenu()"
          >
            <Bookmark :size="15" />
            我的收藏
          </RouterLink>
          <RouterLink
            v-if="projectStore.boardEnabled"
            class="mobile-nav-link"
            :class="{ active: projectsActive }"
            to="/projects"
            @click="closeMobileMenu()"
          >
            <FolderGit2 :size="15" />
            项目展示
          </RouterLink>
          <RouterLink
            class="mobile-nav-link"
            :class="{ active: columnsActive }"
            to="/columns"
            @click="closeMobileMenu()"
          >
            <BookOpen :size="15" />
            专栏
          </RouterLink>
          <RouterLink
            class="mobile-nav-link"
            :class="{ active: tagsActive }"
            to="/tags"
            @click="closeMobileMenu()"
          >
            <Tags :size="15" />
            标签
          </RouterLink>
          <RouterLink
            class="mobile-nav-link"
            :class="{ active: usersActive }"
            to="/users"
            @click="closeMobileMenu()"
          >
            <UsersRound :size="15" />
            开发者
          </RouterLink>
          <RouterLink
            class="mobile-nav-link"
            :class="{ active: route.name === 'notifications' }"
            :to="{ name: 'notifications' }"
            @click="closeMobileMenu()"
          >
            <Bell :size="15" />
            通知
            <span v-if="notificationStore.unread > 0" class="menu-unread" aria-hidden="true">
              {{ notificationBadge }}
            </span>
          </RouterLink>
          <RouterLink
            class="mobile-nav-link"
            :class="{ active: route.name === 'my-projects' }"
            :to="{ name: 'my-projects' }"
            @click="closeMobileMenu()"
          >
            <FolderGit2 :size="15" />
            我的项目
          </RouterLink>
          <RouterLink
            v-if="sessionStore.canWriteColumns && !sessionStore.isAdmin"
            class="mobile-nav-link"
            :class="{ active: route.name === 'my-columns' }"
            :to="{ name: 'my-columns' }"
            @click="closeMobileMenu()"
          >
            <BookOpen :size="15" />
            我的专栏
          </RouterLink>
          <RouterLink
            v-if="sessionStore.isAdmin"
            class="mobile-nav-link"
            :class="{ active: String(route.name).startsWith('admin-') }"
            :to="{ name: 'admin-dashboard' }"
            @click="closeMobileMenu()"
          >
            <ShieldCheck :size="15" />
            管理后台
          </RouterLink>
        </div>
      </div>
    </Transition>
  </header>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { RouteLocationRaw } from 'vue-router'
import {
  Bell,
  Bookmark,
  BookOpen,
  ChevronDown,
  Code2,
  Command,
  FolderGit2,
  LogIn,
  LogOut,
  Menu,
  MessageSquareText,
  Moon,
  PenLine,
  Rss,
  ShieldCheck,
  Sun,
  Tags,
  UserRound,
  UsersRound,
  X,
} from 'lucide-vue-next'
import UserAvatar from '@/components/common/UserAvatar.vue'
import SearchBox from '@/components/search/SearchBox.vue'
import { useFollowStore } from '@/stores/follows'
import { useNotificationStore } from '@/stores/notifications'
import { useProjectStore } from '@/stores/projects'
import { useSessionStore } from '@/stores/session'
import { useThemeStore } from '@/stores/theme'
import { useToastStore } from '@/stores/toast'
import { formatCompact } from '@/utils/format'
import { resolveRedirect } from '@/utils/navigation'

const route = useRoute()
const router = useRouter()
const sessionStore = useSessionStore()
const projectStore = useProjectStore()
const notificationStore = useNotificationStore()
const followStore = useFollowStore()
const themeStore = useThemeStore()
const toastStore = useToastStore()
const searchDraft = ref('')
const searchBox = ref<InstanceType<typeof SearchBox> | null>(null)
const profileMenuRef = ref<HTMLElement | null>(null)
const profileMenuOpen = ref(false)
const mobileMenuRef = ref<HTMLElement | null>(null)
const mobileMenuButtonRef = ref<HTMLButtonElement | null>(null)
const mobileMenuOpen = ref(false)

const brandTarget = computed<RouteLocationRaw>(() =>
  sessionStore.isAuthenticated ? { name: 'questions' } : { name: 'welcome' },
)

const askTarget = computed<RouteLocationRaw>(() =>
  sessionStore.isAuthenticated ? { name: 'ask' } : { name: 'login', query: { redirect: '/ask' } },
)

const loginTarget = computed<RouteLocationRaw>(() => ({
  name: 'login',
  query: { redirect: resolveRedirect(route.query.redirect) },
}))

const questionsActive = computed(() =>
  ['questions', 'question-detail'].includes(String(route.name)),
)
const projectsActive = computed(() => ['projects', 'project-detail'].includes(String(route.name)))
const columnsActive = computed(() => ['columns', 'column-detail'].includes(String(route.name)))
const tagsActive = computed(() => ['tags', 'tag-detail'].includes(String(route.name)))
const usersActive = computed(() => ['users', 'user-profile'].includes(String(route.name)))
const notificationBadge = computed(() =>
  notificationStore.unread > 99 ? '99+' : String(notificationStore.unread),
)
const notificationAria = computed(() =>
  notificationStore.unread > 0 ? `通知, ${notificationStore.unread} 条未读` : '通知',
)

watch(
  () => sessionStore.user?.id ?? null,
  (userId) => {
    if (userId) {
      void notificationStore.refreshUnread()
      void followStore.loadStatus()
    } else {
      notificationStore.clear()
      followStore.reset()
    }
  },
  { immediate: true },
)

watch(
  () => route.query.q,
  (value) => {
    searchDraft.value = typeof value === 'string' ? value : ''
  },
  { immediate: true },
)

function openCommandPalette(): void {
  closeProfileMenu()
  closeMobileMenu()
  window.dispatchEvent(new CustomEvent('swstack:open-command-palette'))
}

function submitSearch(value: string): void {
  const keyword = value.trim()
  if (!keyword) {
    void router.push({ name: 'search' })
    return
  }
  void router.push({ name: 'search', query: { q: keyword } })
}

function closeProfileMenu(): void {
  profileMenuOpen.value = false
}

function toggleMobileMenu(): void {
  mobileMenuOpen.value = !mobileMenuOpen.value
  if (mobileMenuOpen.value) {
    closeProfileMenu()
  }
}

function closeMobileMenu(restoreFocus = false): void {
  if (!mobileMenuOpen.value) {
    return
  }
  mobileMenuOpen.value = false
  if (restoreFocus) {
    mobileMenuButtonRef.value?.focus()
  }
}

async function signOut(): Promise<void> {
  closeProfileMenu()
  closeMobileMenu()
  await sessionStore.logout().catch(() => undefined)
  toastStore.info('已退出登录')
  await router.push({ name: 'welcome' })
}

function handleDocumentClick(event: MouseEvent): void {
  const target = event.target as Node | null
  if (
    profileMenuOpen.value &&
    target &&
    profileMenuRef.value &&
    !profileMenuRef.value.contains(target)
  ) {
    closeProfileMenu()
  }
  if (
    mobileMenuOpen.value &&
    target &&
    mobileMenuRef.value &&
    !mobileMenuRef.value.contains(target) &&
    !mobileMenuButtonRef.value?.contains(target)
  ) {
    closeMobileMenu()
  }
}

function handleShortcut(event: KeyboardEvent): void {
  if (event.key === 'Escape') {
    closeProfileMenu()
    closeMobileMenu(true)
    return
  }
  const target = event.target as HTMLElement | null
  const isTyping =
    target instanceof HTMLInputElement ||
    target instanceof HTMLTextAreaElement ||
    target?.isContentEditable
  if (event.key === '/' && !isTyping) {
    event.preventDefault()
    searchBox.value?.focus()
  }
}

watch(
  () => route.fullPath,
  () => {
    closeProfileMenu()
    closeMobileMenu()
  },
)

onMounted(() => {
  window.addEventListener('keydown', handleShortcut)
  document.addEventListener('click', handleDocumentClick)
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleShortcut)
  document.removeEventListener('click', handleDocumentClick)
})
</script>

<style scoped>
.site-header {
  position: sticky;
  top: 0;
  z-index: 40;
  height: var(--header-height);
  border-top: 2px solid var(--brand);
  border-bottom: 1px solid var(--border);
  background: color-mix(in srgb, var(--surface) 90%, transparent);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  box-shadow: 0 1px 2px rgba(24, 22, 18, 0.03);
}

.header-inner {
  display: flex;
  height: 100%;
  align-items: center;
  gap: 16px;
}

.brand {
  display: inline-flex;
  flex: 0 0 auto;
  align-items: center;
  gap: 8px;
  color: var(--text);
}

.brand:hover {
  color: var(--text);
}

.brand-mark {
  display: inline-flex;
  width: 30px;
  height: 30px;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  background: var(--brand);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.18);
  color: #ffffff;
  transition:
    transform 180ms cubic-bezier(0.2, 0.9, 0.3, 1.3),
    background-color 140ms ease;
}

.brand:hover .brand-mark {
  transform: translateY(-1px) rotate(-4deg);
  background: var(--brand-hover);
}

.brand-name {
  font-size: 17px;
  font-weight: 700;
  letter-spacing: -0.45px;
}

.primary-nav {
  display: flex;
  align-self: stretch;
  align-items: stretch;
  border-left: 1px solid var(--border);
}

.nav-link {
  display: inline-flex;
  align-items: center;
  padding: 0 13px;
  border-bottom: 2px solid transparent;
  color: var(--text-secondary);
  font-size: 13px;
  transition:
    color 140ms ease,
    background-color 140ms ease,
    border-color 160ms ease;
}

.theme-icon-enter-active,
.theme-icon-leave-active {
  transition:
    opacity 130ms ease,
    transform 160ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

.theme-icon-enter-from {
  opacity: 0;
  transform: rotate(-35deg) scale(0.75);
}

.theme-icon-leave-to {
  opacity: 0;
  transform: rotate(35deg) scale(0.75);
}

.menu-pop-enter-active,
.menu-pop-leave-active {
  transform-origin: top right;
  transition:
    opacity 140ms ease,
    transform 160ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

.menu-pop-enter-from,
.menu-pop-leave-to {
  opacity: 0;
  transform: translateY(-4px) scale(0.96);
}

.drawer-slide-enter-active,
.drawer-slide-leave-active {
  transition:
    opacity 150ms ease,
    transform 180ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

.drawer-slide-enter-from,
.drawer-slide-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

.nav-link:hover {
  background: var(--surface-subtle);
  color: var(--text);
}

.nav-link.active {
  border-bottom-color: var(--brand);
  color: var(--text);
  font-weight: 600;
}

.header-actions {
  display: flex;
  flex: 0 0 auto;
  align-items: center;
  gap: 7px;
  margin-left: auto;
}

.notification-button {
  position: relative;
}

.mobile-menu-button {
  display: none;
}

.mobile-nav-drawer {
  display: none;
  border-top: 1px solid var(--border);
  background: var(--surface);
  box-shadow: 0 8px 24px rgba(18, 24, 30, 0.12);
}

.mobile-nav-inner {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
  padding-top: 10px;
  padding-bottom: 12px;
}

.mobile-nav-link {
  display: flex;
  min-height: 36px;
  align-items: center;
  gap: 8px;
  padding: 0 10px;
  border: 1px solid var(--border);
  border-radius: 3px;
  background: var(--surface-subtle);
  color: var(--text-secondary);
  font-size: 13px;
}

.mobile-nav-link:hover,
.mobile-nav-link.active {
  border-color: var(--brand-border);
  background: var(--brand-soft);
  color: var(--text);
  font-weight: 600;
}

.mobile-project-link {
  display: none;
}

.mobile-column-link {
  display: none;
}

.notification-count {
  position: absolute;
  top: 1px;
  right: 0;
  min-width: 14px;
  height: 14px;
  padding: 0 3px;
  border: 1px solid var(--surface);
  border-radius: 7px;
  background: var(--brand);
  color: #ffffff;
  font-size: 8.5px;
  font-weight: 600;
  line-height: 12px;
  text-align: center;
}

.menu-unread {
  min-width: 16px;
  margin-left: auto;
  padding: 0 5px;
  border-radius: 8px;
  background: var(--brand-soft);
  color: var(--brand-hover);
  font-size: 9px;
  line-height: 15px;
  text-align: center;
}

.ask-button {
  height: 32px;
  margin-left: 2px;
  padding: 0 12px;
}

.profile-menu {
  position: relative;
}

.profile-trigger {
  display: flex;
  height: 38px;
  align-items: center;
  gap: 7px;
  margin-left: 2px;
  padding: 3px 6px;
  border: 1px solid transparent;
  border-radius: 3px;
  background: transparent;
  color: var(--text);
}

.profile-trigger:hover,
.profile-trigger[aria-expanded='true'] {
  border-color: var(--border);
  background: var(--surface-subtle);
  color: var(--text);
}

.profile-copy {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.profile-name {
  max-width: 84px;
  overflow: hidden;
  font-size: 12px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.profile-reputation {
  color: var(--text-muted);
  font-size: 10.5px;
}

.profile-chevron {
  color: var(--text-faint);
  transition: transform 120ms ease;
}

.profile-chevron.rotated {
  transform: rotate(180deg);
}

.login-button {
  height: 32px;
  padding: 0 10px;
}

.profile-dropdown {
  position: absolute;
  top: calc(100% + 6px);
  right: 0;
  z-index: 60;
  width: 208px;
  padding: 5px;
  border: 1px solid var(--border-strong);
  border-radius: 3px;
  background: var(--surface);
  box-shadow: 0 7px 20px rgba(18, 24, 30, 0.12);
}

.profile-dropdown-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 3px 6px;
  margin-bottom: 4px;
  padding: 8px 9px 9px;
  border-bottom: 1px solid var(--border);
}

.dropdown-name {
  color: var(--text);
  font-size: 12.5px;
  font-weight: 600;
}

.dropdown-handle {
  color: var(--text-faint);
  font-size: 10.5px;
}

.dropdown-role {
  padding: 1px 5px;
  border: 1px solid var(--border);
  border-radius: 2px;
  background: var(--surface-subtle);
  color: var(--text-muted);
  font-size: 9.5px;
}

.dropdown-role.admin {
  border-color: var(--brand-border);
  background: var(--brand-soft);
  color: var(--brand-hover);
}

.profile-menu-item {
  display: flex;
  width: 100%;
  min-height: 32px;
  align-items: center;
  gap: 8px;
  padding: 0 9px;
  border: 0;
  border-radius: 2px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 12px;
  text-align: left;
}

.profile-menu-item:hover {
  background: var(--surface-muted);
  color: var(--text);
}

.profile-menu-divider {
  height: 1px;
  margin: 4px 2px;
  background: var(--border);
}

.signout-button {
  color: var(--danger);
}

.signout-button:hover {
  background: color-mix(in srgb, var(--danger) 12%, transparent);
  color: var(--danger);
}

.profile-skeleton {
  width: 76px;
  height: 30px;
}

@media (max-width: 1020px) {
  .header-inner {
    gap: 10px;
  }

  .nav-link {
    padding: 0 9px;
  }

  .profile-copy,
  .profile-chevron {
    display: none;
  }
}

@media (max-width: 820px) {
  .primary-nav {
    display: none;
  }

  .mobile-menu-button {
    display: inline-flex;
  }

  .mobile-nav-drawer {
    display: block;
  }

  .mobile-project-link {
    display: inline-flex;
  }

  .mobile-column-link {
    display: inline-flex;
  }

  .profile-skeleton {
    width: 30px;
  }
}

@media (max-width: 640px) {
  .site-header {
    height: auto;
  }

  .header-inner {
    flex-wrap: wrap;
    gap: 8px;
    padding-top: 8px;
    padding-bottom: 8px;
  }

  .brand-name {
    font-size: 16px;
  }

  .mobile-project-link,
  .mobile-column-link {
    display: none;
  }

  .header-actions {
    gap: 5px;
  }

  .ask-button {
    width: 32px;
    padding: 0;
  }

  .ask-label {
    display: none;
  }

  .profile-trigger {
    padding: 2px;
  }
}
</style>
