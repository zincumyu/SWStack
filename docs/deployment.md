# 上线前检查清单

FastAPI 后端当前适用于本地开发与校内演示；部署到公网环境前请确认以下事项：

1. **生产环境变量**：设置 `SWSTACK_ENV=production`（自动禁用演示账号默认密码、关闭 `/docs` 与 `/openapi.json` 并默认启用 `Secure` Cookie）。
2. **HTTPS 与反向代理**：在 Nginx / Caddy 层终止 TLS，开启 HSTS，并设置请求体大小上限（如 256 KB，图片上传单独放宽至 6 MB）。
3. **跨站与账号流程**：视部署架构补充 CSRF Token、邮箱验证与密码重置流程；多 worker 部署时将登录限流存储切换为 Redis。
4. **静态上传与数据库**：项目/专栏接口接入真实后端时，图片应存入对象存储并校验 MIME/文件头与归属；高并发场景建议迁移至 PostgreSQL。
5. **前端静态托管**：构建产物在 `dist/`，配置单页应用回退到 `index.html`，并在托管层配置 `Content-Security-Policy`。
