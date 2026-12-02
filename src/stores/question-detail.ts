import { defineStore } from 'pinia'
import { ref } from 'vue'
import { ApiError } from '@/api/errors'
import { questionApi } from '@/api/questions'
import type { AcceptAnswerResult, Answer, QuestionComment, QuestionDetail } from '@/api/types'
import { getErrorMessage } from '@/utils/errors'

export const useQuestionDetailStore = defineStore('question-detail', () => {
  const question = ref<QuestionDetail | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const notFound = ref(false)
  const answerVoteBusyIds = ref<number[]>([])
  const acceptBusyId = ref<number | null>(null)
  let requestSequence = 0
  const answerVoteSequence = new Map<number, number>()

  function isAnswerVoting(answerId: number): boolean {
    return answerVoteBusyIds.value.includes(answerId)
  }

  async function load(id: number): Promise<void> {
    const sequence = ++requestSequence
    loading.value = true
    error.value = null
    notFound.value = false
    question.value = null

    try {
      const result = await questionApi.get(id)
      if (sequence === requestSequence) {
        question.value = result
      }
    } catch (cause) {
      if (sequence !== requestSequence) {
        return
      }
      error.value = getErrorMessage(cause)
      notFound.value = cause instanceof ApiError && cause.status === 404
    } finally {
      if (sequence === requestSequence) {
        loading.value = false
      }
    }
  }

  async function vote(value: -1 | 0 | 1): Promise<void> {
    const current = question.value
    if (!current) {
      return
    }
    const questionId = current.id
    const next = current.viewerVote === value ? 0 : value
    const result = await questionApi.vote(questionId, next)
    if (question.value?.id !== questionId) {
      return
    }
    question.value.score = result.score
    question.value.viewerVote = result.viewerVote
  }

  async function toggleBookmark(): Promise<boolean> {
    const current = question.value
    if (!current) {
      return false
    }
    const questionId = current.id
    const result = await questionApi.bookmark(questionId, !current.bookmarked)
    if (question.value?.id !== questionId) {
      return result.bookmarked
    }
    question.value.bookmarked = result.bookmarked
    return result.bookmarked
  }

  async function submitAnswer(body: string): Promise<Answer> {
    const current = question.value
    if (!current) {
      throw new Error('问题尚未加载')
    }
    const questionId = current.id
    const answer = await questionApi.createAnswer(questionId, { body })
    if (question.value?.id === questionId) {
      question.value.answersList.push(answer)
      question.value.answerCount = question.value.answersList.length
      question.value.lastActivityAt = answer.createdAt
    }
    return answer
  }

  async function voteAnswer(answerId: number, value: -1 | 0 | 1): Promise<void> {
    const current = question.value
    if (!current || isAnswerVoting(answerId)) {
      return
    }
    const questionId = current.id
    const target = current.answersList.find((answer) => answer.id === answerId)
    if (!target) {
      return
    }
    const next = target.viewerVote === value ? 0 : value
    const voteSeq = (answerVoteSequence.get(answerId) ?? 0) + 1
    answerVoteSequence.set(answerId, voteSeq)
    answerVoteBusyIds.value = [...answerVoteBusyIds.value, answerId]
    try {
      const result = await questionApi.voteAnswer(answerId, next)
      if (answerVoteSequence.get(answerId) !== voteSeq) {
        return
      }
      const latest = question.value
      if (latest?.id !== questionId) {
        return
      }
      const latestTarget = latest.answersList.find((answer) => answer.id === answerId)
      if (latestTarget) {
        latestTarget.score = result.score
        latestTarget.viewerVote = result.viewerVote
      }
    } finally {
      if (answerVoteSequence.get(answerId) === voteSeq) {
        answerVoteBusyIds.value = answerVoteBusyIds.value.filter((id) => id !== answerId)
      }
    }
  }

  async function acceptAnswer(answerId: number): Promise<AcceptAnswerResult | null> {
    const current = question.value
    if (!current || acceptBusyId.value !== null) {
      return null
    }
    const questionId = current.id
    acceptBusyId.value = answerId
    try {
      const result = await questionApi.acceptAnswer(answerId)
      const latest = question.value
      if (latest?.id === questionId) {
        for (const item of latest.answersList) {
          item.accepted = item.id === result.answerId ? result.accepted : false
        }
        latest.hasAcceptedAnswer = result.hasAcceptedAnswer
      }
      return result
    } finally {
      if (acceptBusyId.value === answerId) {
        acceptBusyId.value = null
      }
    }
  }

  async function addQuestionComment(body: string): Promise<QuestionComment> {
    const current = question.value
    if (!current) {
      throw new Error('问题尚未加载')
    }
    const questionId = current.id
    const comment = await questionApi.createComment(questionId, { body })
    if (question.value?.id === questionId) {
      question.value.comments.push(comment)
      question.value.lastActivityAt = comment.createdAt
    }
    return comment
  }

  async function addAnswerComment(answerId: number, body: string): Promise<QuestionComment> {
    const current = question.value
    if (!current) {
      throw new Error('问题尚未加载')
    }
    const questionId = current.id
    const comment = await questionApi.createAnswerComment(answerId, { body })
    const latest = question.value
    if (latest?.id === questionId) {
      const target = latest.answersList.find((item) => item.id === answerId)
      if (target) {
        target.comments.push(comment)
        latest.lastActivityAt = comment.createdAt
      }
    }
    return comment
  }

  function reset(): void {
    requestSequence += 1
    answerVoteSequence.clear()
    answerVoteBusyIds.value = []
    acceptBusyId.value = null
    question.value = null
    loading.value = false
    error.value = null
    notFound.value = false
  }

  return {
    question,
    loading,
    error,
    notFound,
    acceptBusyId,
    isAnswerVoting,
    load,
    vote,
    toggleBookmark,
    submitAnswer,
    voteAnswer,
    acceptAnswer,
    addQuestionComment,
    addAnswerComment,
    reset,
  }
})
