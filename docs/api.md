# API 契约速查

响应支持直接返回 JSON 对象或 `{ "data": ... }` 包裹；错误返回 `{ "detail": "..." }` 或 `{ "message": "..." }`。完整 TypeScript 类型见 [`src/api/types.ts`](../src/api/types.ts)。

## 认证与会话

| 方法 | 路径                   | 说明                                 |
| ---- | ---------------------- | ------------------------------------ |
| POST | `/api/auth/login`      | 邮箱密码登录，设置 `HttpOnly` Cookie |
| POST | `/api/auth/logout`     | 登出当前会话                         |
| POST | `/api/auth/logout-all` | 撤销当前账号全部设备会话             |
| GET  | `/api/session/me`      | 获取当前登录用户（未登录返回 `401`） |

## 问答、评论与收藏

| 方法 | 路径                          | 说明                                               |
| ---- | ----------------------------- | -------------------------------------------------- |
| GET  | `/api/questions`              | 问题分页（`page`, `pageSize`, `sort`, `tag`, `q`） |
| GET  | `/api/questions/:id`          | 问题详情（原子递增浏览量）                         |
| POST | `/api/questions`              | 发布问题（标题 8–200，正文 20–20000，1–5 个标签）  |
| POST | `/api/questions/:id/vote`     | 问题投票（`value`: `-1 \| 0 \| 1`）                |
| POST | `/api/questions/:id/bookmark` | 收藏 / 取消收藏问题                                |
| GET  | `/api/me/bookmarks`           | 当前用户的收藏问题分页                             |
| POST | `/api/questions/:id/answers`  | 发布回答（正文 20–20000）                          |
| POST | `/api/questions/:id/comments` | 评论问题（正文 5–600）                             |
| POST | `/api/answers/:id/vote`       | 回答投票（`value`: `-1 \| 0 \| 1`）                |
| POST | `/api/answers/:id/accept`     | 采纳 / 取消采纳回答（仅提问者或管理员）            |
| POST | `/api/answers/:id/comments`   | 评论回答（正文 5–600）                             |

## 标签、开发者、关注与搜索

| 方法 | 路径                        | 说明                                                |
| ---- | --------------------------- | --------------------------------------------------- |
| GET  | `/api/tags`                 | 公开标签目录                                        |
| GET  | `/api/users`                | 公开开发者目录                                      |
| GET  | `/api/users/:handle`        | 开发者主页                                          |
| GET  | `/api/me/follows`           | 当前账号已关注的开发者与标签                        |
| POST | `/api/users/:handle/follow` | 关注 / 取消关注开发者                               |
| POST | `/api/tags/:slug/follow`    | 关注 / 取消关注标签                                 |
| GET  | `/api/feed/following`       | 关注动态分页流                                      |
| GET  | `/api/search`               | 全站搜索（`q`, `type`, `sort`, `page`, `pageSize`） |
| GET  | `/api/search/suggest`       | 搜索联想建议                                        |
| GET  | `/api/search/trending`      | 热门搜索词                                          |
| GET  | `/api/community/overview`   | 社区统计、热门标签与活跃开发者                      |

## 通知、项目、专栏与后台

- **通知**：`GET /api/notifications`、`GET /api/notifications/unread-count`、`PATCH /api/notifications/:id`、`POST /api/notifications/read-all`。
- **上传（Mock 契约）**：`POST /api/uploads/images`（JPG/PNG/WebP，单张 ≤ 5MB）。
- **项目（Mock 契约）**：`/api/projects/*`、`/api/projects/mine/*`、`/api/projects/:id/applications`、`/api/project-applications/:id`、`/api/project-updates/mine/:id`。
- **专栏（Mock 契约）**：`/api/columns/*`、`/api/my/columns/*`。
- **管理后台（Mock 契约）**：`/api/admin/overview`、`/api/admin/{questions,projects,columns,users,tags}/*`。
