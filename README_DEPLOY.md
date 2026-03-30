# 服务部署说明

## 快速启动

### 方式一：使用启动脚本（推荐）

```bash
./start_services.sh
```

这个脚本会自动：
1. 检查并激活Python虚拟环境
2. 安装Python依赖（如果需要）
3. 安装前端依赖（如果需要）
4. 启动后端服务（端口5000）
5. 启动前端服务（端口5173）

### 方式二：手动启动

#### 1. 启动后端服务

```bash
# 激活虚拟环境
source venv/bin/activate

# 启动后端（生产版本，端口5000）
python appProduction.py

# 或启动开发版本（端口8000）
python app.py
```

#### 2. 启动前端服务

在新的终端窗口中：

```bash
cd frontEnd
pnpm run dev
```

## 服务地址

- **后端API**: http://localhost:5000 (appProduction.py) 或 http://localhost:8000 (app.py)
- **前端界面**: http://localhost:5173

## 停止服务

- 如果使用启动脚本：按 `Ctrl+C` 停止所有服务
- 如果手动启动：在各个终端窗口中按 `Ctrl+C`

## 日志文件

- 后端日志：`logs/backend.log`（使用启动脚本时）
- 前端日志：`logs/frontend.log`（使用启动脚本时）

## 注意事项

1. **端口占用**：如果端口被占用，请先关闭占用端口的程序
2. **依赖安装**：首次运行会自动安装依赖，可能需要一些时间
3. **虚拟环境**：确保使用项目目录下的虚拟环境（venv）

## 系统要求

- Python 3.8+ & <3.12（建议使用3.11）
- Node.js 16.0+
- npm 8.0+ 或 pnpm

## 故障排查

### 后端启动失败

1. 检查Python版本：`python3 --version`
2. 检查虚拟环境：`source venv/bin/activate`
3. 重新安装依赖：`pip install -r requirements.txt`
4. 查看日志：`cat logs/backend.log`

### 前端启动失败

1. 检查Node.js版本：`node --version`
2. 检查pnpm：`pnpm --version`（如果没有，运行 `npm install -g pnpm`）
3. 重新安装依赖：`cd frontEnd && pnpm install`
4. 查看日志：`cat logs/frontend.log`

### 端口冲突

如果端口被占用：

```bash
# 查找占用端口的进程
lsof -i :5000  # 后端端口
lsof -i :5173  # 前端端口

# 杀死进程（替换PID为实际进程ID）
kill -9 <PID>
```
