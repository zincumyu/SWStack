import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { adminApi } from '@/api/admin'
import { authApi } from '@/api/auth'
import { ApiError } from '@/api/errors'
import { setUnauthorizedHandler } from '@/api/http'
import { projectApi } from '@/api/projects'
import { questionApi } from '@/api/questions'
import { useAdminStore } from '@/stores/admin'
import { useQuestionDetailStore } from '@/stores/question-detail'
import { useSearchAssistStore } from '@/stores/search-assist'
import { useSessionStore } from '@/stores/session'
import { renderMarkdown } from '@/utils/markdown'

describe('Q&A interactions, bookmarks, and regression guards', () => {
  beforeEach(async () => {
    setActivePinia(createPinia())
    setUnauthorizedHandler(null)
    window.localStorage.clear()
    window.sessionStorage.clear()
    await authApi.logout().catch(() => undefined)
  })

  it('supports accepting answers, adding comments, and listing bookmarks in mock API', async () => {
    await authApi.login({
      email: 'admin@swstack.dev',
      password: 'admin123',
      remember: false,
    })

    const created = await questionApi.create({
      title: '测试采纳回答与评论功能的示例问题',
      body: '这是一个用于验证采纳回答、评论与我的收藏功能的完整描述内容。',
      tags: ['vue3'],
    })

    const answer = await questionApi.createAnswer(created.id, {
      body: '这里给出一个完整的测试回答，长度超过二十个字符以便通过校验。',
    })

    const accepted = await questionApi.acceptAnswer(answer.id)
    expect(accepted.accepted).toBe(true)
    expect(accepted.hasAcceptedAnswer).toBe(true)

    const qComment = await questionApi.createComment(created.id, {
      body: '补充一点复现环境信息供大家参考',
    })
    expect(qComment.body).toContain('复现环境')

    const aComment = await questionApi.createAnswerComment(answer.id, {
      body: '这个思路很清晰，感谢分享！',
    })
    expect(aComment.body).toContain('清晰')

    await questionApi.bookmark(created.id, true)
    const bookmarks = await questionApi.bookmarks({ page: 1, pageSize: 10 })
    expect(bookmarks.items.some((item) => item.id === created.id)).toBe(true)

    // Non-author student cannot accept someone else's answer.
    await authApi.login({
      email: 'student@swstack.dev',
      password: 'student123',
      remember: false,
    })
    await expect(questionApi.acceptAnswer(answer.id)).rejects.toMatchObject({ status: 403 })
  })

  it('prevents concurrent answer votes while a vote request is in flight', async () => {
    const store = useQuestionDetailStore()
    let resolveVote!: (value: { score: number; viewerVote: -1 | 0 | 1 }) => void
    const voteSpy = vi.spyOn(questionApi, 'voteAnswer').mockImplementation(
      () =>
        new Promise((resolve) => {
          resolveVote = resolve
        }),
    )

    store.question = {
      id: 101,
      title: 'Test question',
      excerpt: 'excerpt',
      body: 'body',
      score: 10,
      answerCount: 1,
      viewCount: 10,
      hasAcceptedAnswer: false,
      isFeatured: false,
      tags: [],
      author: {
        id: 1,
        name: 'A',
        handle: 'a',
        reputation: 10,
        avatarColor: '#000',
        title: 'dev',
      },
      createdAt: new Date().toISOString(),
      lastActivityAt: new Date().toISOString(),
      viewerVote: 0,
      bookmarked: false,
      comments: [],
      related: [],
      answersList: [
        {
          id: 501,
          questionId: 101,
          body: 'answer',
          score: 3,
          accepted: false,
          viewerVote: 0,
          author: {
            id: 2,
            name: 'B',
            handle: 'b',
            reputation: 10,
            avatarColor: '#111',
            title: 'dev',
          },
          createdAt: new Date().toISOString(),
          comments: [],
        },
      ],
    }

    const first = store.voteAnswer(501, 1)
    expect(store.isAnswerVoting(501)).toBe(true)
    // Second concurrent click on the same answer is ignored while in flight.
    await store.voteAnswer(501, -1)
    expect(voteSpy).toHaveBeenCalledTimes(1)

    resolveVote({ score: 4, viewerVote: 1 })
    await first
    expect(store.isAnswerVoting(501)).toBe(false)
    expect(store.question.answersList[0].score).toBe(4)
    expect(store.question.answersList[0].viewerVote).toBe(1)

    voteSpy.mockRestore()
  })

  it('blocks project team applications when the project board is closed', async () => {
    await authApi.login({
      email: 'admin@swstack.dev',
      password: 'admin123',
      remember: false,
    })
    await adminApi.updateProjectBoard(false)
    try {
      await expect(
        projectApi.apply(2, {
          skills: ['Vue 3'],
          focus: '前端页面开发',
          message: '希望能加入项目一起完善前端交互体验，每周可以投入八小时左右。',
        }),
      ).rejects.toMatchObject({ status: 403 })
    } finally {
      await adminApi.updateProjectBoard(true)
    }
  })

  it('invalidates search assist trending cache when admin updates a tag', async () => {
    await authApi.login({
      email: 'admin@swstack.dev',
      password: 'admin123',
      remember: false,
    })
    const searchAssist = useSearchAssistStore()
    const adminStore = useAdminStore()
    await searchAssist.loadTrending(true)
    expect(searchAssist.trending.length).toBeGreaterThan(0)

    await adminStore.loadTags(true)
    const firstTag = adminStore.tags[0]
    await adminStore.updateTag(firstTag.slug, { status: firstTag.status })
    expect(searchAssist.trending).toEqual([])
  })

  it('triggers global unauthorized handler on mid-session 401 and expires session', async () => {
    const onUnauthorized = vi.fn()
    setUnauthorizedHandler(onUnauthorized)

    const sessionStore = useSessionStore()
    await sessionStore.login({
      email: 'student@swstack.dev',
      password: 'student123',
      remember: false,
    })
    expect(sessionStore.isAuthenticated).toBe(true)

    // Simulate expired session storage while store still holds user.
    window.sessionStorage.clear()
    await expect(questionApi.bookmarks()).rejects.toBeInstanceOf(ApiError)
    expect(onUnauthorized).toHaveBeenCalledWith('/me/bookmarks')

    expect(sessionStore.expire()).toBe(true)
    expect(sessionStore.isAuthenticated).toBe(false)
    expect(sessionStore.expire()).toBe(false)
  })

  it('demotes markdown headings and strips duplicate leading article titles', () => {
    const html = renderMarkdown('# Vue 3 指南\n\n## 第一步\n\n正文内容', {
      demoteHeadings: true,
      stripLeadingTitle: 'Vue 3 指南',
    })
    expect(html).not.toContain('<h1>')
    expect(html).not.toContain('Vue 3 指南')
    expect(html).toContain('<h3>第一步</h3>')

    const demoted = renderMarkdown('# 子标题\n\n段落', { demoteHeadings: true })
    expect(demoted).not.toContain('<h1>')
    expect(demoted).toContain('<h2>子标题</h2>')
  })
})
