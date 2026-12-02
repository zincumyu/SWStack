# SWStack

面向高校开发者的技术问答与项目协作社区。前端基于 Vue 3 + TypeScript + Vite，内置完整 Mock 层，并附带可运行的 FastAPI + SQLite 后端。

## 核心功能

- **技术问答**：Markdown 提问与回答（代码高亮 + DOMPurify 清洗）、投票、采纳回答、问题与回答评论、我的收藏（`/bookmarks`）。
- **发现与关注**：全站搜索（含输入联想、热词与最近记录）、关注开发者与标签、`关注动态` 聚合流。
- **项目与专栏**：校园项目展示、封面/截图上传、开发日志、组队申请与负责人审核、授权作者专栏与资源清单。
- **体验与后台**：浅色/深色主题自动切换、`Ctrl+K` 快捷命令面板、站内通知、移动端抽屉导航与管理员治理后台（`/admin`）。

## 快速开始

环境要求：Node.js 20.19+ / 22.12+，npm >= 10。

```bash
git clone https://github.com/zincumyu/SWStack.git
cd SWStack
npm install
npm run dev
```

打开 `http://localhost:5173`，默认启用 Mock 数据，登录页可直接一键填入演示账号：

| 角色   | 邮箱                  | 密码         |
| ------ | --------------------- | ------------ |
| 管理员 | `admin@swstack.dev`   | `admin123`   |
| 学生   | `student@swstack.dev` | `student123` |

### 接入 FastAPI 后端

启动后端（需要 Python 3.13 + `uv`）：

```bash
cd server && uv sync && uv run uvicorn app.main:app --reload --port 8000
```

在仓库根目录新建 `.env` 并重启前端（Vite 已将 `/api` 代理至 `127.0.0.1:8000`）：

```bash
VITE_USE_MOCK=false
VITE_API_BASE_URL=/api
```

## 常用脚本

| 命令                   | 说明                      |
| ---------------------- | ------------------------- |
| `npm run dev`          | 启动本地开发服务器        |
| `npm run build`        | 类型检查并构建到 `dist/`  |
| `npm test`             | 运行 Vitest 单元测试      |
| `npm run lint`         | ESLint 代码检查           |
| `npm run format:check` | Prettier 格式检查         |
| `npm run typecheck`    | Vue / TypeScript 类型检查 |

## 目录结构

```text
src/
  api/          接口契约与 Axios / Mock 传输切换
  mocks/        本地演示数据与内存路由
  stores/       Pinia 状态管理
  components/   通用组件、问答、项目、专栏、搜索、后台外壳
  views/        页面视图与管理后台页面
server/         FastAPI + SQLite 后端与 pytest 测试套件
tests/          Vitest 前端单元测试
e2e/            Chrome DevTools 端到端冒烟与巡检脚本
```

## 相关文档

- [API 契约速查](docs/api.md)
- [FastAPI 后端说明](server/README.md)
- [上线前检查清单](docs/deployment.md)
- [参与贡献](CONTRIBUTING.md)

## 许可

[MIT](LICENSE)
