import { defineStore } from 'pinia'
import { ref } from 'vue'
import { searchApi } from '@/api/search'
import type { TrendingSearchTerm } from '@/api/types'
import { getErrorMessage } from '@/utils/errors'

export const useSearchAssistStore = defineStore('search-assist', () => {
  const trending = ref<TrendingSearchTerm[]>([])
  const trendingLoading = ref(false)
  const trendingError = ref<string | null>(null)
  let trendingPromise: Promise<void> | null = null
  let generation = 0

  function loadTrending(force = false): Promise<void> {
    if (trendingPromise) {
      return trendingPromise
    }
    if (trending.value.length > 0 && !force) {
      return Promise.resolve()
    }

    const requestGeneration = ++generation
    trendingLoading.value = true
    trendingError.value = null
    const request = searchApi
      .trending()
      .then((result) => {
        if (requestGeneration !== generation) {
          return
        }
        trending.value = result
      })
      .catch((cause) => {
        if (requestGeneration !== generation) {
          return
        }
        trendingError.value = getErrorMessage(cause)
      })
      .finally(() => {
        if (requestGeneration !== generation) {
          return
        }
        trendingLoading.value = false
        trendingPromise = null
      })

    trendingPromise = request
    return request
  }

  function reset(): void {
    generation += 1
    trendingPromise = null
    trending.value = []
    trendingLoading.value = false
    trendingError.value = null
  }

  return {
    trending,
    trendingLoading,
    trendingError,
    loadTrending,
    reset,
  }
})
