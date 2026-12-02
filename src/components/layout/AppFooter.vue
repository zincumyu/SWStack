<template>
  <footer ref="footerRef" class="site-footer" :class="{ revealed }">
    <div class="footer-inner page-container">
      <div class="footer-top">
        <p class="footer-tagline">把问题讲清楚，把答案留下来</p>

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

      <div class="footer-wordmark-wrap" aria-hidden="true">
        <div class="footer-wordmark">
          <span
            v-for="(glyph, index) in wordmarkGlyphs"
            :key="`${glyph}-${index}`"
            class="wordmark-glyph"
            :style="{
              '--glyph-offset': `${glyphOffsets[index]}px`,
              '--glyph-delay': `${index * 35}ms`,
            }"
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
const glyphOffsets = [0, 0, -6, -12, -8, -16, -22]

const projectStore = useProjectStore()
const sessionStore = useSessionStore()
const footerRef = ref<HTMLElement | null>(null)
const revealed = ref(false)
let observer: IntersectionObserver | null = null

onMounted(() => {
  if (typeof window === 'undefined' || typeof IntersectionObserver === 'undefined') {
    revealed.value = true
    return
  }
  const el = footerRef.value
  if (!el) {
    revealed.value = true
    return
  }
  observer = new IntersectionObserver(
    (entries) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        revealed.value = true
        observer?.disconnect()
        observer = null
      }
    },
    { threshold: 0.15 },
  )
  observer.observe(el)
})

onBeforeUnmount(() => {
  observer?.disconnect()
  observer = null
})
</script>

<style scoped>
.site-footer {
  border-top: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
}

.footer-inner {
  padding-top: 52px;
  padding-bottom: 24px;
}

.footer-top {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 24px;
  align-items: start;
}

.footer-tagline {
  grid-column: 1 / span 5;
  margin: 0;
  color: var(--text);
  font-size: clamp(20px, 2.2vw, 26px);
  font-weight: 500;
  letter-spacing: -0.025em;
  line-height: 1.35;
}

.footer-nav {
  grid-column: 7 / span 6;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 24px;
}

.nav-col {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.nav-caption {
  margin-bottom: 14px;
  color: var(--text-muted);
  font-size: 12.5px;
  font-weight: 500;
  line-height: 1.4;
}

.nav-col a {
  padding: 4px 0;
  color: var(--text);
  font-size: 13.5px;
  font-weight: 450;
  line-height: 1.55;
  transition: color 140ms ease;
}

.nav-col a:hover {
  color: var(--brand);
}

.footer-wordmark-wrap {
  margin-top: 48px;
  padding-bottom: 14px;
  overflow: hidden;
  user-select: none;
}

.footer-wordmark {
  display: flex;
  align-items: baseline;
  color: var(--text);
  font-size: clamp(56px, 14.2vw, 188px);
  font-weight: 600;
  letter-spacing: -0.05em;
  line-height: 0.92;
}

.wordmark-glyph {
  display: inline-block;
  transform: translateY(var(--glyph-offset, 0px));
  transition: transform 760ms cubic-bezier(0.22, 1, 0.36, 1) var(--glyph-delay, 0ms);
}

.site-footer.revealed .wordmark-glyph {
  transform: translateY(0);
}

.footer-bottom {
  border-top: 1px solid var(--border);
}

.footer-bottom-inner {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  align-items: center;
  gap: 24px;
  min-height: 68px;
  padding-top: 16px;
  padding-bottom: 18px;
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
  gap: 8px 20px;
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
    padding-top: 38px;
  }

  .footer-top,
  .footer-bottom-inner {
    grid-template-columns: minmax(0, 1fr);
    gap: 28px;
  }

  .footer-tagline,
  .footer-nav,
  .colophon-brand,
  .colophon-links {
    grid-column: 1 / -1;
  }

  .footer-wordmark-wrap {
    margin-top: 34px;
  }

  .footer-bottom-inner {
    gap: 10px;
  }
}

@media (max-width: 520px) {
  .footer-inner {
    padding-top: 30px;
    padding-bottom: 16px;
  }

  .footer-wordmark {
    font-size: clamp(46px, 16vw, 76px);
  }

  .colophon-links {
    gap: 6px 14px;
    font-size: 12px;
  }
}
</style>
