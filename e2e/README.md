# 端到端与页面巡检脚本

基于 Chrome DevTools Protocol 的独立浏览器脚本（不纳入 CI，需本地启动应用与带调试端口的无头 Chrome）。

## 准备与运行

```bash
python -m pip install requests websocket-client pillow
# 启动前端 (Mock 或 VITE_USE_MOCK=false 接真实后端)
cd .. && npm run dev -- --port 5173
# 启动无头 Chrome
chrome --headless --remote-debugging-port=9225 --user-data-dir=%TEMP%/swstack-cdp
# 运行脚本
cd e2e && python -I smoke.py
```

| 脚本                  | 用途                                 |
| --------------------- | ------------------------------------ |
| `smoke.py`            | 真实 FastAPI 后端核心流程端到端冒烟  |
| `ui_audit.py`         | 全路由桌面/移动截图与布局溢出巡检    |
| `ui_a11y.py`          | 地标、标题层级与表单标签无障碍扫描   |
| `ui_mobile_all.py`    | 全量已登录路由移动端遍历检查         |
| `ui_states.py`        | 空态、错误态、表单校验与关键交互验证 |
| `ui_check_filters.py` | 验证筛选与排序结果变化               |

可通过 `APP_URL`、`CDP_URL` 覆盖默认地址，输出写入系统临时目录。
