# SWStack API (FastAPI + SQLite)

为前端提供核心真实后端闭环：Cookie 会话认证、问答/评论/采纳/投票/收藏、标签与开发者、关注与关注动态、全站搜索、社区概览与站内通知。

## 启动与测试

环境要求：Python 3.13 + `uv`。

```bash
cd server
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

- 健康检查：`GET http://127.0.0.1:8000/api/health`
- 首次启动会自动创建并初始化 `server/data/swstack.db`（删除该文件即可重置演示数据）。
- 运行测试：`uv run pytest`（每个测试使用独立临时数据库）。

## 环境变量（均为可选）

| 变量                         | 默认值                        | 说明                                           |
| ---------------------------- | ----------------------------- | ---------------------------------------------- |
| `SWSTACK_ENV`                | `development`                 | 设为 `production` 自动关闭演示口令与公开文档   |
| `SWSTACK_DB_URL`             | `sqlite:///./data/swstack.db` | SQLAlchemy 数据库连接串（兼容 `DATABASE_URL`） |
| `SWSTACK_CORS_ORIGINS`       | 本地 `5173` / `4173`          | 允许的跨域来源，逗号分隔                       |
| `SWSTACK_COOKIE_SECURE`      | `false`（生产默认 `true`）    | HTTPS 环境下设为 `true`                        |
| `SWSTACK_SEED_DEMO_ACCOUNTS` | `true`（生产默认 `false`）    | 空库初始化时是否写入演示账号密码               |
| `SWSTACK_ENABLE_DOCS`        | `true`（生产默认 `false`）    | 是否暴露 `/docs`、`/redoc` 与 `/openapi.json`  |
| `SWSTACK_LOGIN_RATE_LIMIT`   | `10`                          | 单个 `IP + 邮箱` 在窗口内最大失败登录次数      |
| `SWSTACK_LOGIN_RATE_WINDOW`  | `60`                          | 登录限流时间窗口（秒）                         |

## 已实现与待扩展范围

- **已实现**：认证会话、问答/回答/采纳/评论/投票/收藏、标签、开发者、关注关系与关注动态、全站搜索（含联想与热词）、社区概览、站内通知。完整接口见 [`docs/api.md`](../docs/api.md)。
- **待扩展**：图片上传、项目展示/审核、专栏与管理后台接口；当前 `GET /api/projects/board` 返回 `{ "enabled": false }`，前端会自动隐藏未接入入口。
