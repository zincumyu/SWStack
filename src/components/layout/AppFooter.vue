<template>
  <footer ref="footerRef" class="site-footer">
    <div class="footer-inner page-container">
      <div class="footer-top">
        <nav class="footer-nav" aria-label="页脚导航">
          <template v-if="sessionStore.isAuthenticated">
            <div class="nav-col">
              <span class="nav-caption">社区</span>
              <RouterLink to="/">问答</RouterLink>
              <RouterLink to="/following">关注动态</RouterLink>
              <RouterLink to="/bookmarks">我的收藏</RouterLink>
              <RouterLink v-if="projectStore.boardEnabled" to="/projects">项目展示</RouterLink>
              <RouterLink to="/columns">专栏</RouterLink>
              <RouterLink to="/tags">标签</RouterLink>
              <RouterLink to="/users">开发者</RouterLink>
            </div>

            <div class="nav-col">
              <span class="nav-caption">参与</span>
              <RouterLink to="/ask">提出问题</RouterLink>
              <RouterLink to="/my/projects">我的项目</RouterLink>
              <RouterLink to="/notifications">站内通知</RouterLink>
              <RouterLink to="/search">全站搜索</RouterLink>
              <RouterLink to="/welcome">新手指南</RouterLink>
              <RouterLink v-if="sessionStore.isAdmin" to="/admin">管理后台</RouterLink>
            </div>
          </template>

          <template v-else>
            <div class="nav-col">
              <span class="nav-caption">开始</span>
              <RouterLink to="/welcome">新手指南</RouterLink>
              <RouterLink to="/login">登录社区</RouterLink>
            </div>

            <div class="nav-col">
              <span class="nav-caption">开源</span>
              <a
                href="https://github.com/zincumyu/SWStack"
                target="_blank"
                rel="noopener noreferrer"
              >
                GitHub 仓库
              </a>
              <RouterLink to="/welcome#start-title">三步上手</RouterLink>
            </div>
          </template>
        </nav>
      </div>

      <div
        class="footer-wordmark-wrap"
        aria-hidden="true"
        @mouseleave="hoveredIndex = null"
        @click="triggerWave"
      >
        <div class="footer-wordmark" :class="{ rippling }">
          <span
            v-for="(glyph, index) in wordmarkGlyphs"
            :key="`${glyph}-${index}`"
            class="wordmark-glyph"
            :class="{
              active: hoveredIndex === index,
              neighbor: hoveredIndex !== null && Math.abs(hoveredIndex - index) === 1,
            }"
            :style="glyphStyle(index)"
            @mouseenter="hoveredIndex = index"
          >
            {{ glyph }}
          </span>
        </div>
      </div>
    </div>

    <div class="footer-bottom">
      <div class="footer-bottom-inner page-container">
        <span class="colophon-brand">SWStack</span>

        <div class="colophon-links">
          <RouterLink to="/welcome">新手指南</RouterLink>
          <a href="https://github.com/zincumyu/SWStack" target="_blank" rel="noopener noreferrer">
            GitHub
          </a>
          <span>MIT 许可</span>
          <span>© {{ year }} SWStack</span>
          <span>{{ useMockApi ? '演示模式' : 'FastAPI' }}</span>
        </div>
      </div>
    </div>
  </footer>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { useMockApi } from '@/api/http'
import { useProjectStore } from '@/stores/projects'
import { useSessionStore } from '@/stores/session'

const year = new Date().getFullYear()
const wordmarkGlyphs = ['S', 'W', 'S', 't', 'a', 'c', 'k']
const scrollOffsets = [-6, -14, -26, -38, -22, -44, -56]
const scrollTilts = [-1.5, 1.2, -2.2, 2.6, -1.8, 2.8, -3.2]
const hoverTilts = [-3, 2, -2.5, 3, -2, 2.5, -3.5]

const projectStore = useProjectStore()
const sessionStore = useSessionStore()
const footerRef = ref<HTMLElement | null>(null)
const scrollProgress = ref(1)
const hoveredIndex = ref<number | null>(null)
const rippling = ref(false)
let rafId: number | null = null
let rippleTimer: number | null = null

function glyphStyle(index: number): Record<string, string> {
  const remaining = Math.max(0, 1 - scrollProgress.value)
  let y = scrollOffsets[index] * remaining
  let rot = scrollTilts[index] * remaining

  if (hoveredIndex.value === index) {
    y -= 16
    rot += hoverTilts[index]
  } else if (hoveredIndex.value !== null && Math.abs(hoveredIndex.value - index) === 1) {
    y -= 7
    rot += hoverTilts[index] * 0.4
  }

  return {
    '--glyph-y': `${y.toFixed(1)}px`,
    '--glyph-rot': `${rot.toFixed(2)}deg`,
    '--wave-delay': `${index * 45}ms`,
  }
}

function updateScrollProgress(): void {
  rafId = null
  const el = footerRef.value
  if (!el || typeof window === 'undefined') {
    scrollProgress.value = 1
    return
  }
  const rect = el.getBoundingClientRect()
  const viewportH = window.innerHeight || 800
  const span = Math.max(220, rect.height * 0.85)
  const entered = viewportH - rect.top
  const raw = entered / span
  scrollProgress.value = Math.min(1, Math.max(0, raw))
}

function handleScroll(): void {
  if (rafId !== null) {
    return
  }
  rafId = window.requestAnimationFrame(updateScrollProgress)
}

function triggerWave(): void {
  if (rippleTimer !== null) {
    window.clearTimeout(rippleTimer)
  }
  rippling.value = false
  window.requestAnimationFrame(() => {
    rippling.value = true
    rippleTimer = window.setTimeout(() => {
      rippling.value = false
      rippleTimer = null
    }, 680)
  })
}

onMounted(() => {
  if (typeof window === 'undefined') {
    return
  }
  const prefersReduced =
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (prefersReduced) {
    scrollProgress.value = 1
    return
  }
  updateScrollProgress()
  window.addEventListener('scroll', handleScroll, { passive: true })
  window.addEventListener('resize', handleScroll, { passive: true })
})

onBeforeUnmount(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('scroll', handleScroll)
    window.removeEventListener('resize', handleScroll)
  }
  if (rafId !== null) {
    window.cancelAnimationFrame(rafId)
  }
  if (rippleTimer !== null) {
    window.clearTimeout(rippleTimer)
  }
})
</script>

<style scoped>
.site-footer {
  border-top: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  overflow-x: clip;
}

.footer-inner {
  padding-top: 68px;
  padding-bottom: 36px;
}

.footer-top {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 24px;
  align-items: start;
}

.footer-nav {
  grid-column: 7 / span 6;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 36px;
}

.nav-col {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
}

.nav-caption {
  margin-bottom: 14px;
  color: var(--text-muted);
  font-size: 12.5px;
  font-weight: 500;
  line-height: 1.4;
}

.nav-col a {
  padding: 5px 0;
  color: var(--text);
  font-size: 13.5px;
  font-weight: 450;
  line-height: 1.5;
  transition:
    color 150ms ease,
    transform 180ms cubic-bezier(0.22, 1, 0.36, 1);
}

.nav-col a:hover {
  color: var(--brand);
  transform: translateX(3px);
}

.footer-wordmark-wrap {
  margin-top: 72px;
  padding: 26px 0 12px;
  overflow: visible;
  cursor: pointer;
  user-select: none;
}

.footer-wordmark {
  display: flex;
  align-items: baseline;
  color: var(--text);
  font-size: clamp(62px, 15.6vw, 212px);
  font-weight: 700;
  letter-spacing: -0.055em;
  line-height: 0.88;
}

.wordmark-glyph {
  display: inline-block;
  transform: translate3d(0, var(--glyph-y, 0px), 0) rotate(var(--glyph-rot, 0deg));
  transition:
    transform 340ms cubic-bezier(0.22, 1.35, 0.36, 1),
    color 180ms ease;
  will-change: transform;
}

.wordmark-glyph.active {
  color: var(--brand);
}

.wordmark-glyph.neighbor {
  color: color-mix(in srgb, var(--text) 78%, var(--brand));
}

.footer-wordmark.rippling .wordmark-glyph {
  animation: glyph-wave 520ms cubic-bezier(0.22, 1.35, 0.36, 1) var(--wave-delay, 0ms);
}

@keyframes glyph-wave {
  0% {
    transform: translate3d(0, 0, 0) rotate(0deg);
  }
  42% {
    transform: translate3d(0, -22px, 0) rotate(-3deg);
    color: var(--brand);
  }
  100% {
    transform: translate3d(0, 0, 0) rotate(0deg);
  }
}

.footer-bottom {
  border-top: 1px solid var(--border);
}

.footer-bottom-inner {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  align-items: center;
  gap: 24px;
  min-height: 76px;
  padding-top: 20px;
  padding-bottom: 22px;
}

.colophon-brand {
  grid-column: 1 / span 5;
  color: var(--text-muted);
  font-size: 15px;
  font-weight: 600;
  letter-spacing: -0.03em;
}

.colophon-links {
  grid-column: 7 / span 6;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 24px;
  color: var(--text-muted);
  font-size: 12.5px;
}

.colophon-links a {
  color: var(--text-muted);
  transition: color 140ms ease;
}

.colophon-links a:hover {
  color: var(--text);
}

@media (max-width: 900px) {
  .footer-inner {
    padding-top: 48px;
    padding-bottom: 24px;
  }

  .footer-top,
  .footer-bottom-inner {
    grid-template-columns: minmax(0, 1fr);
    gap: 24px;
  }

  .footer-nav,
  .colophon-brand,
  .colophon-links {
    grid-column: 1 / -1;
  }

  .footer-wordmark-wrap {
    margin-top: 48px;
    padding-top: 18px;
  }

  .footer-bottom-inner {
    min-height: 64px;
    gap: 10px;
  }
}

@media (max-width: 520px) {
  .footer-inner {
    padding-top: 38px;
    padding-bottom: 18px;
  }

  .footer-nav {
    gap: 20px;
  }

  .footer-wordmark-wrap {
    margin-top: 36px;
  }

  .footer-wordmark {
    font-size: clamp(46px, 16.2vw, 82px);
  }

  .colophon-links {
    gap: 8px 16px;
    font-size: 12px;
  }
}
</style>
