# 参与贡献

## 开发与提交前检查

环境要求：Node.js 20.19+ / 22.12+（推荐 22 LTS）、npm >= 10。

```bash
npm install
npm run dev

# 提交前请确认以下检查全部通过
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
```

若改动了 `server/`，另在 `server/` 目录执行 `uv run pytest`。

## 协作约定

- 从 `main` 切出短生命周期分支，提交前可执行 `npm run format` 自动格式化。
- 严禁提交 `.env`、密钥、个人隐私信息、`node_modules` 或 `dist`。
- PR 说明改动与验证方式，涉及 UI 改动请附桌面与移动端截图。
