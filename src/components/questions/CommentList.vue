<template>
  <div v-if="comments.length > 0 || canComment" class="comment-block">
    <ul v-if="comments.length > 0" class="comment-list">
      <li v-for="item in comments" :key="item.id" class="comment-item">
        <span class="comment-body">{{ item.body }}</span>
        <span class="comment-meta">
          <span class="comment-separator" aria-hidden="true" />
          <RouterLink
            class="comment-author"
            :to="{ name: 'user-profile', params: { handle: item.author.handle } }"
          >
            {{ item.author.name }}
          </RouterLink>
          <time :datetime="item.createdAt">{{ formatRelativeTime(item.createdAt) }}</time>
        </span>
      </li>
    </ul>

    <div v-if="canComment" class="comment-composer">
      <button v-if="!composing" class="comment-trigger" type="button" @click="openComposer">
        添加评论
      </button>

      <form v-else class="comment-form" @submit.prevent="handleSubmit">
        <textarea
          ref="textareaRef"
          v-model="draft"
          class="comment-input"
          rows="2"
          maxlength="600"
          aria-label="评论内容"
          placeholder="补充上下文、追问细节或给出简短建议 (至少 5 个字符)"
          :disabled="submitting"
        />
        <div class="comment-form-foot">
          <span class="comment-hint" :class="{ warning: trimmedLength > 0 && trimmedLength < 5 }">
            <template v-if="trimmedLength < 5">至少 5 个字符</template>
            <template v-else>{{ trimmedLength }}/600</template>
          </span>
          <div class="comment-form-actions">
            <button
              class="btn btn-ghost btn-sm"
              type="button"
              :disabled="submitting"
              @click="cancel"
            >
              取消
            </button>
            <button
              class="btn btn-primary btn-sm"
              type="submit"
              :disabled="submitting || trimmedLength < 5"
            >
              {{ submitting ? '发送中...' : '发送评论' }}
            </button>
          </div>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, ref } from 'vue'
import type { QuestionComment } from '@/api/types'
import { formatRelativeTime } from '@/utils/format'

const props = withDefaults(
  defineProps<{
    comments: QuestionComment[]
    canComment?: boolean
    submitting?: boolean
  }>(),
  {
    canComment: false,
    submitting: false,
  },
)

const emit = defineEmits<{
  submit: [body: string, onSuccess: () => void]
}>()

const composing = ref(false)
const draft = ref('')
const textareaRef = ref<HTMLTextAreaElement | null>(null)
const trimmedLength = computed(() => draft.value.trim().length)

function openComposer(): void {
  composing.value = true
  void nextTick(() => {
    textareaRef.value?.focus()
  })
}

function cancel(): void {
  composing.value = false
  draft.value = ''
}

function handleSubmit(): void {
  if (props.submitting || trimmedLength.value < 5) {
    return
  }
  emit('submit', draft.value.trim(), () => {
    draft.value = ''
    composing.value = false
  })
}
</script>

<style scoped>
.comment-block {
  margin-top: 11px;
}

.comment-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.comment-item {
  padding: 4px 0;
  color: var(--text-secondary);
  font-size: 12px;
  line-height: 1.6;
}

.comment-body {
  overflow-wrap: anywhere;
}

.comment-meta {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin-left: 5px;
  color: var(--text-faint);
  font-size: 10.5px;
  white-space: nowrap;
}

.comment-separator {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: var(--border-strong);
}

.comment-author {
  color: var(--link);
}

.comment-author:hover {
  color: var(--link-hover);
}

.comment-item + .comment-item {
  border-top: 1px dashed var(--border);
}

.comment-composer {
  margin-top: 6px;
}

.comment-trigger {
  display: inline-flex;
  min-height: 28px;
  align-items: center;
  padding: 2px 6px;
  margin-left: -6px;
  border: 0;
  border-radius: 3px;
  background: transparent;
  color: var(--text-muted);
  font-size: 12px;
}

.comment-trigger:hover {
  background: var(--surface-muted);
  color: var(--link-hover);
}

.comment-form {
  margin-top: 4px;
  padding: 8px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--surface-subtle);
}

.comment-input {
  display: block;
  width: 100%;
  min-height: 54px;
  padding: 7px 9px;
  resize: vertical;
  border: 1px solid var(--border-strong);
  border-radius: 3px;
  outline: 0;
  background: var(--surface);
  color: var(--text);
  font-size: 12.5px;
  line-height: 1.5;
}

.comment-input:focus {
  border-color: var(--brand);
  box-shadow: 0 0 0 2px var(--brand-soft);
}

.comment-form-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 7px;
}

.comment-hint {
  color: var(--text-faint);
  font-size: 11px;
}

.comment-hint.warning {
  color: var(--brand-hover);
}

.comment-form-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}
</style>
