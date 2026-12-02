import axios from 'axios'
import { ApiError } from './errors'
import { mockRequest } from '@/mocks/server'

export interface ApiRequestConfig {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  params?: Record<string, unknown>
  data?: unknown
}

interface ApiEnvelope<T> {
  data: T
  message?: string
}

export const useMockApi = import.meta.env.VITE_USE_MOCK !== 'false'

type UnauthorizedHandler = (url: string) => void
let unauthorizedHandler: UnauthorizedHandler | null = null

export function setUnauthorizedHandler(handler: UnauthorizedHandler | null): void {
  unauthorizedHandler = handler
}

const SKIP_UNAUTHORIZED_URLS = new Set(['/auth/login', '/auth/logout', '/session/me'])

function notifyUnauthorized(url: string): void {
  if (!unauthorizedHandler) {
    return
  }
  const normalized = url.split('?')[0] ?? url
  if (SKIP_UNAUTHORIZED_URLS.has(normalized)) {
    return
  }
  unauthorizedHandler(normalized)
}

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 15000,
  withCredentials: true,
  headers: {
    Accept: 'application/json',
  },
})

function isEnvelope<T>(value: unknown): value is ApiEnvelope<T> {
  return typeof value === 'object' && value !== null && 'data' in value
}

export async function request<T>(config: ApiRequestConfig): Promise<T> {
  if (useMockApi) {
    try {
      return await mockRequest<T>(config)
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        notifyUnauthorized(config.url)
      }
      throw error
    }
  }

  try {
    const response = await http.request<ApiEnvelope<T> | T>({
      url: config.url,
      method: config.method ?? 'GET',
      params: config.params,
      data: config.data,
    })
    const payload = response.data
    return isEnvelope<T>(payload) ? payload.data : payload
  } catch (error) {
    if (axios.isAxiosError(error)) {
      const status = error.response?.status ?? 500
      const payload = error.response?.data as { message?: string; detail?: string } | undefined
      if (status === 401) {
        notifyUnauthorized(config.url)
      }
      throw new ApiError(payload?.message || payload?.detail || error.message || '请求失败', status)
    }
    throw error
  }
}
