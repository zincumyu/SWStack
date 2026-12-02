<template>
  <div class="page-container">
    <div class="content-grid">
      <div class="primary-column">
        <header class="page-heading">
          <div class="eyebrow">
            <span class="eyebrow-mark" aria-hidden="true" />
            BOOKMARKS
          </div>
          <h1>我的收藏</h1>
          <p>保存下来以便反复查阅的问题与优质解答.</p>
        </header>

        <QuestionFeedNav active="bookmarks" />

        <section class="panel bookmarks-panel" aria-label="收藏的问题列表">
          <div class="bookmarks-toolbar">
            <span class="bookmarks-count">{{ total }} 条收藏</span>
            <button
              class="btn btn-ghost btn-sm"
              type="button"
              :disabled="loading"
              @click="load(page)"
            >
              <RefreshCw :size="13" />
              刷新
            </button>
          </div>

          <div v-if="loading && items.length === 0" class="bookmarks-loading" aria-busy="true">
            <div v-for="index in 4" :key="index" class="bookmark-skeleton">
              <span class="skeleton sk-title" />
              <span class="skeleton sk-line" />
              <span class="skeleton sk-meta" />
            </div>
          </div>

          <div v-else-if="error" class="bookmarks-state">
            <EmptyState title="加载收藏失败" :description="error">
              <button class="btn btn-secondary btn-sm" type="button" @click="load(page)">
                重试
              </button>
            </EmptyState>
          </div>

          <div v-else-if="items.length === 0" class="bookmarks-state">
            <EmptyState
              title="还没有收藏任何问题"
              description="浏览问题详情时点击左侧收藏按钮, 方便日后快速回看."
            >
              <RouterLink class="btn btn-primary btn-sm" to="/">去浏览问题</RouterLink>
            </EmptyState>
          </div>

          <template v-else>
            <div class="bookmark-list">
              <div v-for="question in items" :key="question.id" class="bookmark-row">
                <QuestionListItem :question="question" class="bookmark-card" />
                <div class="bookmark-row-actions">
                  <button
                    class="btn btn-ghost btn-sm remove-button"
                    type="button"
                    :disabled="removingId === question.id"
                    @click="removeBookmark(question.id)"
                  >
                    <BookmarkX :size="13" />
                    {{ removingId === question.id ? '取消中...' : '取消收藏' }}
                  </button>
                </div>
              </div>
            </div>

            <AdminPagination
              v-if="total > pageSize"
              :page="page"
              :page-size="pageSize"
              :total="total"
              :disabled="loading"
              @change="load"
            />
          </template>
        </section>
      </div>

      <aside class="sidebar-rail">
        <CommunityOverviewCard />
        <PopularTagsCard />
        <TopMembersCard />
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { BookmarkX, RefreshCw } from 'lucide-vue-next'
import { questionApi } from '@/api/questions'
import type { QuestionSummary } from '@/api/types'
import AdminPagination from '@/components/admin/AdminPagination.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import QuestionFeedNav from '@/components/questions/QuestionFeedNav.vue'
import QuestionListItem from '@/components/questions/QuestionListItem.vue'
import CommunityOverviewCard from '@/components/sidebar/CommunityOverviewCard.vue'
import PopularTagsCard from '@/components/sidebar/PopularTagsCard.vue'
import TopMembersCard from '@/components/sidebar/TopMembersCard.vue'
import { useToastStore } from '@/stores/toast'
import { getErrorMessage } from '@/utils/errors'

const toastStore = useToastStore()
const items = ref<QuestionSummary[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = 12
const loading = ref(false)
const error = ref<string | null>(null)
const removingId = ref<number | null>(null)
let loadSequence = 0

async function load(targetPage = 1): Promise<void> {
  const seq = ++loadSequence
  loading.value = true
  error.value = null
  try {
    const result = await questionApi.bookmarks({ page: targetPage, pageSize })
    if (seq !== loadSequence) {
      return
    }
    if (result.items.length === 0 && targetPage > 1 && result.total > 0) {
      const lastPage = Math.max(1, Math.ceil(result.total / pageSize))
      await load(lastPage)
      return
    }
    items.value = result.items
    total.value = result.total
    page.value = result.page
  } catch (cause) {
    if (seq !== loadSequence) {
      return
    }
    items.value = []
    total.value = 0
    error.value = getErrorMessage(cause)
  } finally {
    if (seq === loadSequence) {
      loading.value = false
    }
  }
}

async function removeBookmark(questionId: number): Promise<void> {
  if (removingId.value !== null) {
    return
  }
  removingId.value = questionId
  try {
    await questionApi.bookmark(questionId, false)
    items.value = items.value.filter((item) => item.id !== questionId)
    total.value = Math.max(0, total.value - 1)
    toastStore.info('已取消收藏')
    if (items.value.length === 0 && total.value > 0) {
      void load(Math.max(1, page.value - 1))
    }
  } catch (cause) {
    toastStore.error(getErrorMessage(cause))
  } finally {
    if (removingId.value === questionId) {
      removingId.value = null
    }
  }
}

onMounted(() => {
  void load(1)
})
</script>

<style scoped>
.page-heading {
  margin-bottom: 18px;
}

.eyebrow {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  color: var(--text-faint);
  font-family: var(--font-mono);
  font-size: 9.5px;
  letter-spacing: 0.1em;
}

.eyebrow-mark {
  width: 5px;
  height: 5px;
  background: var(--brand);
}

.page-heading h1 {
  margin: 0 0 6px;
  color: var(--text);
  font-size: 27px;
  font-weight: 600;
  letter-spacing: -0.6px;
  line-height: 1.25;
}

.page-heading p {
  margin: 0;
  color: var(--text-muted);
  font-size: 13px;
  line-height: 1.65;
}

.bookmarks-panel {
  overflow: hidden;
}

.bookmarks-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 14px;
  border-bottom: 1px solid var(--border);
  background: var(--surface-subtle);
}

.bookmarks-count {
  color: var(--text-muted);
  font-size: 12px;
}

.bookmarks-loading {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.bookmark-skeleton {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border);
}

.sk-title {
  width: 66%;
  height: 18px;
}

.sk-line {
  width: 92%;
  height: 14px;
}

.sk-meta {
  width: 34%;
  height: 12px;
}

.bookmark-row {
  border-bottom: 1px solid var(--border);
}

.bookmark-row:last-child {
  border-bottom: 0;
}

.bookmark-row-actions {
  display: flex;
  justify-content: flex-end;
  padding: 0 14px 10px;
}

.remove-button {
  color: var(--text-muted);
}

.remove-button:hover {
  color: var(--danger);
}
</style>
