<template>
  <footer class="site-footer">
    <div class="footer-accent-line" aria-hidden="true" />
    <div class="footer-inner page-container">
      <div class="footer-main">
        <div class="footer-identity">
          <RouterLink
            class="footer-brand-link"
            :to="sessionStore.isAuthenticated ? '/' : '/welcome'"
            @click="triggerLogoPush"
          >
            <BrandLogo ref="footerLogoRef" size="md" ambient />
            <div class="footer-brand-copy">
              <strong>SWStack</strong>
              <span>把实验楼与宿舍里的报错，沉淀成下一届也能搜到的答案。</span>
            </div>
          </RouterLink>

          <div class="campus-note">
            <span class="note-prompt" aria-hidden="true">$</span>
            <Transition name="motto-swap" mode="out-in">
              <span :key="mottoIndex" class="note-text">{{ currentMotto }}</span>
            </Transition>
            <button
              class="note-shuffle"
              type="button"
              title="换一条校园开发手记"
              aria-label="换一条校园开发手记"
              @click="nextMotto"
            >
              <RefreshCw :size="12" />
              <span>换一句</span>
            </button>
          </div>
        </div>

        <div class="footer-right">
          <nav class="footer-nav" aria-label="页脚导航">
            <template v-if="sessionStore.isAuthenticated">
              <RouterLink to="/">问答</RouterLink>
              <RouterLink to="/following">关注动态</RouterLink>
              <RouterLink to="/bookmarks">我的收藏</RouterLink>
              <RouterLink v-if="projectStore.boardEnabled" to="/projects">项目</RouterLink>
              <RouterLink to="/columns">专栏</RouterLink>
              <RouterLink to="/tags">标签</RouterLink>
              <RouterLink to="/users">开发者</RouterLink>
              <RouterLink to="/ask">提问</RouterLink>
            </template>
            <template v-else>
              <RouterLink to="/welcome">新手指南</RouterLink>
              <RouterLink to="/login">登录进入</RouterLink>
            </template>
          </nav>

          <div class="footer-tools">
            <button
              class="tool-chip"
              type="button"
              title="打开快捷命令面板 (Ctrl+K)"
              @click="openCommandPalette"
            >
              <Command :size="12" aria-hidden="true" />
              <span>命令面板</span>
              <kbd>Ctrl K</kbd>
            </button>

            <button
              v-if="themeStore.canToggle"
              class="tool-chip"
              type="button"
              :title="themeStore.isDark ? '切换到浅色模式' : '切换到深色模式'"
              @click="themeStore.toggleTheme()"
            >
              <Sun v-if="themeStore.isDark" :size="12" aria-hidden="true" />
              <Moon v-else :size="12" aria-hidden="true" />
              <span>{{ themeStore.isDark ? '浅色' : '深色' }}</span>
            </button>

            <button
              class="tool-chip top-chip"
              type="button"
              title="回到页面顶部"
              @click="scrollToTop"
            >
              <ArrowUp :size="12" aria-hidden="true" />
              <span>顶部</span>
            </button>
          </div>
        </div>
      </div>

      <div class="footer-colophon">
        <div class="colophon-left">
          <span v-if="communityStats" class="status-pill">
            <span class="status-dot" aria-hidden="true" />
            {{ formatCompact(communityStats.questionCount) }} 问题 ·
            {{ formatCompact(communityStats.answerCount) }} 回答 · {{ communityStats.solvedRate }}%
            已解决
          </span>
          <span class="runtime-badge">{{ useMockApi ? 'Mock 演示环境' : 'FastAPI 实时后端' }}</span>
        </div>

        <div class="colophon-right">
          <span class="stack-ornament" aria-hidden="true">
            <i />
            <i />
            <i />
          </span>
          <span>© {{ year }} SWStack · MIT · Built for Campus Devs</span>
        </div>
      </div>
    </div>
  </footer>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { ArrowUp, Command, Moon, RefreshCw, Sun } from 'lucide-vue-next'
import { useMockApi } from '@/api/http'
import BrandLogo from '@/components/common/BrandLogo.vue'
import { useCommunityStore } from '@/stores/community'
import { useProjectStore } from '@/stores/projects'
import { useSessionStore } from '@/stores/session'
import { useThemeStore } from '@/stores/theme'
import { formatCompact } from '@/utils/format'

const CAMPUS_MOTTOS = [
  '先写最小复现，问题往往就解了一半。',
  '别怕问基础问题，每个大佬都查过怎么退出 Vim。',
  '好的 commit message，是写给两周后自己的情书。',
  '在本地能跑，在答辩现场也一定能跑。',
  '把踩过的坑写成回答，比存十个书签更有用。',
  '读源码之前，先认真看一眼报错堆栈的最后一行。',
]

const year = new Date().getFullYear()
const communityStore = useCommunityStore()
const projectStore = useProjectStore()
const sessionStore = useSessionStore()
const themeStore = useThemeStore()
const footerLogoRef = ref<InstanceType<typeof BrandLogo> | null>(null)
const mottoIndex = ref(0)

const communityStats = computed(() => communityStore.stats)
const currentMotto = computed(() => CAMPUS_MOTTOS[mottoIndex.value])

function nextMotto(): void {
  mottoIndex.value = (mottoIndex.value + 1) % CAMPUS_MOTTOS.length
}

function triggerLogoPush(): void {
  footerLogoRef.value?.triggerPush()
}

function openCommandPalette(): void {
  window.dispatchEvent(new CustomEvent('swstack:open-command-palette'))
}

function scrollToTop(): void {
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
</script>

<style scoped>
.site-footer {
  position: relative;
  border-top: 1px solid var(--border);
  background: var(--surface);
  overflow: hidden;
}

.footer-accent-line {
  position: absolute;
  top: 0;
  left: 0;
  width: min(360px, 45%);
  height: 2px;
  background: linear-gradient(90deg, var(--brand), transparent);
  pointer-events: none;
}

.footer-inner {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding-top: 24px;
  padding-bottom: 20px;
}

.footer-main {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 28px;
}

.footer-identity {
  display: flex;
  min-width: 0;
  max-width: 470px;
  flex: 1;
  flex-direction: column;
  gap: 12px;
}

.footer-brand-link {
  display: inline-flex;
  align-items: center;
  gap: 11px;
  color: var(--text);
}

.footer-brand-link:hover {
  color: var(--text);
}

.footer-brand-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 2px;
}

.footer-brand-copy strong {
  color: var(--text);
  font-size: 14.5px;
  font-weight: 700;
  letter-spacing: -0.3px;
}

.footer-brand-copy span {
  color: var(--text-muted);
  font-size: 12px;
  line-height: 1.5;
}

.campus-note {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 10px;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--surface-subtle);
  color: var(--text-secondary);
  font-size: 11.5px;
}

.note-prompt {
  flex: 0 0 auto;
  color: var(--brand);
  font-family: var(--font-mono);
  font-weight: 700;
}

.note-text {
  min-width: 0;
  flex: 1;
  line-height: 1.45;
}

.note-shuffle {
  display: inline-flex;
  min-height: 24px;
  flex: 0 0 auto;
  align-items: center;
  gap: 4px;
  padding: 2px 7px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--surface);
  color: var(--text-muted);
  font-size: 11px;
  transition:
    border-color 140ms ease,
    color 140ms ease,
    transform 140ms ease;
}

.note-shuffle:hover {
  border-color: var(--brand-border);
  color: var(--brand-hover);
}

.note-shuffle:hover svg {
  transform: rotate(90deg);
}

.note-shuffle svg {
  transition: transform 240ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

.motto-swap-enter-active,
.motto-swap-leave-active {
  transition:
    opacity 140ms ease,
    transform 160ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

.motto-swap-enter-from {
  opacity: 0;
  transform: translateY(4px);
}

.motto-swap-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

.footer-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 13px;
}

.footer-nav {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 6px 16px;
}

.footer-nav a {
  position: relative;
  padding: 2px 0;
  color: var(--text-secondary);
  font-size: 12.5px;
  transition: color 140ms ease;
}

.footer-nav a::after {
  position: absolute;
  right: 0;
  bottom: 0;
  left: 0;
  height: 1.5px;
  background: var(--brand);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 180ms cubic-bezier(0.2, 0.8, 0.2, 1);
  content: '';
}

.footer-nav a:hover {
  color: var(--text);
}

.footer-nav a:hover::after {
  transform: scaleX(1);
}

.footer-tools {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: 7px;
}

.tool-chip {
  display: inline-flex;
  min-height: 28px;
  align-items: center;
  gap: 5px;
  padding: 3px 9px;
  border: 1px solid var(--border);
  border-radius: 5px;
  background: var(--surface-subtle);
  color: var(--text-secondary);
  font-size: 11.5px;
  transition:
    border-color 140ms ease,
    background-color 140ms ease,
    color 140ms ease,
    transform 120ms ease;
}

.tool-chip:hover {
  border-color: var(--border-strong);
  background: var(--surface-muted);
  color: var(--text);
}

.tool-chip:active {
  transform: scale(0.97);
}

.tool-chip kbd {
  padding: 1px 4px;
  border: 1px solid var(--border);
  border-radius: 3px;
  background: var(--surface);
  color: var(--text-muted);
  font-family: var(--font-mono);
  font-size: 9.5px;
}

.top-chip svg {
  transition: transform 160ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

.top-chip:hover svg {
  transform: translateY(-2px);
}

.footer-colophon {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 18px;
  padding-top: 14px;
  border-top: 1px dashed var(--border);
  color: var(--text-faint);
  font-size: 11px;
}

.colophon-left,
.colophon-right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}

.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--text-muted);
  font-variant-numeric: tabular-nums;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--accepted);
  animation: live-pulse 2.6s ease-out infinite;
}

.runtime-badge {
  padding: 2px 6px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--surface-subtle);
  color: var(--text-muted);
  font-family: var(--font-mono);
  font-size: 10px;
}

.stack-ornament {
  display: inline-flex;
  flex-direction: column;
  gap: 2px;
}

.stack-ornament i {
  display: block;
  height: 2px;
  border-radius: 1px;
  background: var(--border-strong);
}

.stack-ornament i:nth-child(1) {
  width: 11px;
  background: var(--brand);
}

.stack-ornament i:nth-child(2) {
  width: 14px;
}

.stack-ornament i:nth-child(3) {
  width: 9px;
}

@media (max-width: 860px) {
  .footer-main {
    flex-direction: column;
    gap: 18px;
  }

  .footer-identity {
    max-width: none;
    width: 100%;
  }

  .footer-right {
    width: 100%;
    align-items: flex-start;
  }

  .footer-nav,
  .footer-tools {
    justify-content: flex-start;
  }
}

@media (max-width: 520px) {
  .campus-note {
    flex-wrap: wrap;
  }

  .note-shuffle {
    margin-left: auto;
  }
}
</style>
