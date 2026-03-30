# 新前端项目与后端连接指南

## 🎯 项目配置

这个前端项目已经配置好与后端Flask服务器（端口8000）连接。

### 📦 技术栈

- **前端**: React 18 + TypeScript + Vite
- **后端**: Flask (Python) - 运行在端口 8000
- **前端端口**: 3001
- **连接方式**: Vite 开发代理

---

## 🚀 启动步骤

### 1️⃣ 启动后端服务器

在项目根目录打开终端：

```bash
# 在 d:\1-ai-agent\Internet-of-LLM-AI-Agents\ 目录
python appProduction.py
```

**等待输出：**
```
🚀 启动Flask Web服务器...
 * Running on http://0.0.0.0:8000
```

---

### 2️⃣ 启动新前端项目

打开**新的终端窗口**：

```bash
# 进入新前端目录
cd new_frontend

# 首次运行需要安装依赖
npm install

# 启动开发服务器
npm run dev
```

**等待输出：**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3001/
  ➜  Network: http://192.168.x.x:3001/
```

---

### 3️⃣ 访问应用

在浏览器打开：
```
http://localhost:3001
```

---

## 🔗 API 调用说明

### 前端如何调用后端API

由于配置了Vite代理，前端代码使用**相对路径**即可：

```tsx
// ✅ 正确方式 - 使用相对路径
const response = await fetch("/api/chat", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    message: "你好"
  })
});

// ❌ 错误方式 - 不要使用完整URL
const response = await fetch("http://localhost:8000/api/chat", { ... });
```

### 可用的API端点

| 端点 | 说明 | 方法 |
|------|------|------|
| `/api/chat` | AI聊天接口 | POST |
| `/market-trade` | 交易市场 | POST |
| `/youxuan-shopping` | 购物服务 | POST |
| `/api/health` | 健康检查 | GET |
| `/api/status` | 服务状态 | GET |

---

## 🛠️ 代理工作原理

```
用户浏览器 (localhost:3001)
    ↓ 发送请求: fetch("/api/chat")
Vite开发服务器 (port 3001)
    ↓ 代理转发到 http://localhost:8000/api/chat
Flask后端 (port 8000)
    ↓ 处理并返回
Vite开发服务器
    ↓ 返回数据
前端React组件
```

---

## 📂 项目页面结构

- `LoginPage` - 登录页面
- `SignUpPage` - 注册页面  
- `HomePage` - 主页
- `ChatPage` - 聊天页面

---

## 🔍 调试技巧

1. **查看网络请求**
   - 打开浏览器开发者工具（F12）
   - 切换到 Network 标签
   - 发送请求后查看详情

2. **检查后端日志**
   - 在运行 `appProduction.py` 的终端查看日志

3. **确认端口占用**
   ```bash
   # Windows
   netstat -ano | findstr :8000
   netstat -ano | findstr :3001
   ```

---

## ⚡ 快速命令

### 同时启动前后端（Windows）

创建 `start_all.bat`:
```batch
@echo off
start "Backend" cmd /k "python appProduction.py"
timeout /t 3 /nobreak
start "Frontend" cmd /k "cd new_frontend && npm run dev"
```

### 同时启动前后端（Linux/Mac）

创建 `start_all.sh`:
```bash
#!/bin/bash
python appProduction.py &
sleep 3
cd new_frontend && npm run dev
```

---

## 🐛 常见问题

### Q: 前端无法连接后端？
**A:** 检查：
1. 后端是否在 8000 端口运行
2. 前端配置的代理地址是否为 `http://localhost:8000`
3. CORS 是否启用（后端 `CORS(app)`）

### Q: 端口冲突怎么办？
**A:** 修改 `vite.config.ts` 中的 `port: 3001` 改为其他端口

### Q: API返回404？
**A:** 确认后端是否有对应路由，查看 `appProduction.py` 中的 `@app.route` 定义

---

## 📞 技术支持

如有问题，请检查：
1. Node.js 版本 >= 16
2. Python 版本 >= 3.8
3. 所有依赖正确安装
