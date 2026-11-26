# 信息安全审计

审计对象：`feat/follow-search`（Vue 3 前端 + `server/` FastAPI 最小后端）。
方法：手工代码审查 + `npm audit --omit=dev` + `pip-audit` + CI 配置检查；未做渗透测试。
范围：会话与认证、授权与越权、输入校验与拒绝服务、注入与 XSS、密钥与依赖、传输与响应头、供应链。

结论：**没有 Critical。当前适合本地演示，不适合直接公网部署。** 上线前至少处理 P0 三项：演示账号开关、登录限流、输入长度上限。

## 一、发现清单

| 编号 | 等级 | 位置                                                                            | 问题                                                                       | 影响                                               |
| ---- | ---- | ------------------------------------------------------------------------------- | -------------------------------------------------------------------------- | -------------------------------------------------- |
| S-01 | 高   | `server/app/seed.py:503-506`                                                    | 空库自动创建演示管理员/学生账号，密码写在 README                           | 任何按默认配置部署的实例都能被直接登录             |
| S-02 | 高   | `server/app/routers/auth.py:34-43`                                              | 登录无速率限制、无锁定、无验证码                                           | 可在线暴力破解或撞库                               |
| S-03 | 高   | `server/app/schemas.py:8-35`, `server/app/routers/questions.py:145-150,271-276` | 邮箱、密码、标题、正文、回答只有最小长度，没有最大长度                     | 超大请求可撑大 SQLite 行、占满磁盘/内存            |
| S-04 | 中   | `server/app/routers/auth.py:37-43`                                              | 不存在的邮箱直接返回 401，不执行 PBKDF2；停用账号返回 403                  | 通过响应时间/状态码枚举账号                        |
| S-05 | 中   | `server/app/config.py:50`, `server/app/routers/auth.py:49-56`                   | `SWSTACK_COOKIE_SECURE` 默认 `false`                                       | 误用 HTTP 部署时会话 Cookie 明文传输               |
| S-06 | 中   | `server/app/security.py:27`                                                     | PBKDF2-SHA256 120,000 次，低于 OWASP 当前建议的 600,000                    | 口令哈希被拖库后离线破解成本偏低                   |
| S-07 | 中   | `server/app/main.py:60-65`                                                      | FastAPI `/docs`、`/redoc`、`/openapi.json` 默认公开                        | 暴露全部接口与参数结构，便于攻击者枚举             |
| S-08 | 中   | `.github/workflows/ci.yml:25,28,56,67,70,75`                                    | Actions 使用可移动的大版本标签（`@v4` 等）                                 | 上游标签被改写时会在 CI 中执行非预期代码           |
| S-09 | 低   | `server/app/main.py:70-76`                                                      | CORS `allow_methods`/`allow_headers` 为 `*`，且 `allow_credentials=True`   | 来源列表已限定，风险有限；但方法/头应收窄          |
| S-10 | 低   | `server/app/main.py`                                                            | 无 `X-Content-Type-Options`、`X-Frame-Options`、`Referrer-Policy` 等响应头 | 浏览器侧防护缺一层                                 |
| S-11 | 低   | `server/app/routers/questions.py:59-60`, `server/app/routers/search.py:160-161` | 页码只有下限，没有上限                                                     | 超大 `page` 产生巨大 SQLite OFFSET                 |
| S-12 | 低   | `server/app/routers/questions.py:156`                                           | 新问题接受任意自定义标签，每个新 slug 建一条隐藏标签                       | 可无限扩充 `tags` 表                               |
| S-13 | 低   | `server/app/security.py:91-107`                                                 | 过期会话只在被访问时删除，没有定期清理                                     | `sessions` 表只增不减                              |
| S-14 | 低   | `server/app/routers/auth.py:62-76`                                              | 登出只撤销当前会话，没有“登出全部设备”                                     | 其他设备上的会话继续有效                           |
| S-15 | 低   | `server/app/routers/auth.py`                                                    | 没有登录成功/失败审计日志                                                  | 无法发现暴力破解与异常来源                         |
| S-16 | 信息 | `src/mocks/`                                                                    | Mock 模式的“登录”是 `localStorage` 里的用户 ID                             | 不是认证；只能用于演示，不能误当安全边界           |
| S-17 | 信息 | `server/app/database.py`                                                        | SQLite 未开启 `PRAGMA foreign_keys=ON`                                     | 数据完整性问题（已在 `bug.md` 记录），不是信息泄露 |

已知且已记录、本次不重复展开：CSRF 令牌缺失（现依赖 `SameSite=Lax`）、邮箱验证、密码重置、HTTPS 终止。见 `server/README.md` 的 Notes 与 `bug.md` 第四节。

## 二、已具备的防线

- **SQL 注入**：全部通过 SQLAlchemy ORM 参数化查询；原生 SQL 只有常量 `SELECT 1`。
- **XSS**：Markdown 渲染 `html: false`，输出再经 DOMPurify；`v-html` 只用于该清洗结果；用户昵称、通知正文走文本插值。
- **会话**：32 字节随机 token，数据库只存 SHA-256；Cookie `HttpOnly` + `SameSite=Lax`；过期与停用账号在每次解析时校验。
- **口令**：PBKDF2 加盐哈希，`hmac.compare_digest` 常量时间比较。
- **越权**：通知、关注、投票、收藏、回答均按当前会话用户过滤；停用账号无法继续使用会话；项目/专栏/管理接口尚未实现，不存在未保护的特权端点。
- **CORS**：来源为显式列表，不是 `*`；带凭证。
- **密钥**：仓库未跟踪 `.env`、数据库或凭证文件；演示口令只用于种子与文档。
- **依赖**：`npm audit --omit=dev` 0 漏洞；`pip-audit` 无已知漏洞。
- **CI**：工作流权限为 `contents: read`。

## 三、建议的优化项

### P0：公网部署前必须完成

1. **给演示账号加显式开关**
   - 增加 `SWSTACK_SEED_DEMO_ACCOUNTS`，生产默认关闭；或仅在 `SWSTACK_ENV=development` 时写入口令。
   - 关闭时只保留无口令的演示数据，管理员账号改为首次部署时创建。
   - 同步更新 `server/README.md` 的演示账号说明。

2. **登录限流与锁定**
   - 按 `IP + 邮箱` 做滑动窗口：如 5 次/分钟、20 次/小时，超限返回 `429` + `Retry-After`。
   - 连续失败 5 次后指数退避；多 worker 时用 Redis 或数据库计数，不要用进程内字典。
   - 可选：对管理员账号增加更严格的阈值。

3. **输入长度上限**
   - 在 `server/app/schemas.py` 用 `Field(max_length=...)`：
     `email ≤ 254`、`password ≤ 128`、`title ≤ 200`、`body/answer ≤ 20000`、`q ≤ 80`、标签 ≤ 5 个且每个 ≤ 24。
   - 在反向代理层再设请求体上限（如 256 KB），避免绕过应用层。
   - `search.py` 的 `q` 在进入匹配前截断或拒绝超长值。

### P1：尽早完成

4. **消除账号枚举**
   - 用户不存在时也执行一次固定 dummy 哈希，再统一返回 `401 邮箱或密码错误`。
   - 停用账号也返回同样的 401（或至少统一响应时间），把真实原因写入服务端审计日志。

5. **Cookie 安全默认值**
   - 默认 `secure=true`；本地 HTTP 开发通过 `SWSTACK_COOKIE_SECURE=false` 显式降级。
   - 生产环境再由反向代理加 `HSTS`。

6. **提升口令哈希成本**
   - `PBKDF2_ITERATIONS` 提到 `600_000`；哈希串已存迭代次数，可在登录成功时按旧迭代数校验并静默重哈希。

7. **关闭或保护 API 文档**
   - 非开发环境设置 `docs_url=None, redoc_url=None, openapi_url=None`，或给 `/docs` 加管理员鉴权。

8. **固定 GitHub Actions 版本**
   - 改为 commit SHA：
     - `actions/checkout@11d5960a326750d5838078e36cf38b85af677262`
     - `actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020`
     - `actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065`
     - `actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02`
     - `astral-sh/setup-uv@d0cc045d04ccac9d8b7881df0226f9e82c39688e`

9. **安全响应头**
   - 至少加 `X-Content-Type-Options: nosniff`、`X-Frame-Options: DENY`、`Referrer-Policy: no-referrer`。
   - 静态前端由托管层配置 `Content-Security-Policy`；API 可不配 CSP。

### P2：持续加固

10. 给 `questions` / `search` 的 `page` 加上限（如 10,000），与通知接口一致。
11. 限制自定义标签创建：只允许已存在的公开标签，或对每个用户的新 slug 设配额。
12. 增加会话清理任务：定期删除 `expires_at < now` 的记录。
13. 增加“登出全部设备”与登录审计日志（时间、IP、User-Agent、成功/失败，不记录口令）。
14. 收窄 CORS 到实际使用的方法与请求头。
15. 增加 `TrustedHostMiddleware`，只允许部署域名。
16. 后续实现管理接口时，统一加 `get_current_admin` 依赖，并在每个管理路由上显式声明；不要只靠前端隐藏入口。

## 四、验证命令

```bash
npm audit --omit=dev --registry=https://registry.npmjs.org
cd server && uvx pip-audit
cd server && uv run pytest
```

当前结果：npm 0 漏洞；pip-audit 无已知漏洞；后端 46 个测试通过。
