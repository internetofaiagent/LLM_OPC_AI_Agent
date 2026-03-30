#!/bin/bash

# PolyAgent-Web3-AI-Agent-Interoperability-Protocol 服务启动脚本
# 用于Mac/Linux系统

set -e

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  PolyAgent 服务启动脚本${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  虚拟环境不存在，正在创建...${NC}"
    python3 -m venv venv
fi

# 激活虚拟环境
echo -e "${GREEN}📦 激活Python虚拟环境...${NC}"
source venv/bin/activate

# 检查并安装Python依赖
echo -e "${GREEN}📦 检查Python依赖...${NC}"
pip install -q -r requirements.txt

# 检查pnpm
if ! command -v pnpm &> /dev/null; then
    echo -e "${YELLOW}⚠️  pnpm未安装，正在安装...${NC}"
    npm install -g pnpm
fi

# 检查前端依赖
if [ ! -d "frontEnd/node_modules" ]; then
    echo -e "${YELLOW}⚠️  前端依赖未安装，正在安装...${NC}"
    cd frontEnd
    pnpm install
    cd ..
fi

# 创建日志目录
mkdir -p logs

echo ""
echo -e "${GREEN}🚀 开始启动服务...${NC}"
echo ""

# 函数：清理后台进程
cleanup() {
    echo ""
    echo -e "${YELLOW}🛑 正在停止所有服务...${NC}"
    kill $(jobs -p) 2>/dev/null || true
    echo -e "${GREEN}✅ 所有服务已停止${NC}"
    exit 0
}

# 注册清理函数
trap cleanup SIGINT SIGTERM

# 启动后端服务
# 默认使用appProduction.py (端口8000，避免与macOS AirPlay Receiver冲突)
echo -e "${GREEN}1️⃣  启动后端服务 (Flask) on http://localhost:8000${NC}"
python appProduction.py > logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "   后端进程ID: $BACKEND_PID"

# 等待后端启动
sleep 5

# 检查后端是否启动成功
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${RED}❌ 后端服务启动失败，请查看 logs/backend.log${NC}"
    exit 1
fi

# 启动前端服务
echo ""
echo -e "${GREEN}2️⃣  启动前端服务 (Vite) on http://localhost:5173${NC}"
cd frontEnd
pnpm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..
echo "   前端进程ID: $FRONTEND_PID"

# 等待前端启动
sleep 3

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ 所有服务已启动！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}📡 服务地址：${NC}"
echo -e "   后端API: ${GREEN}http://localhost:5000${NC}"
echo -e "   前端界面: ${GREEN}http://localhost:5173${NC}"
echo ""
echo -e "${YELLOW}📝 日志文件：${NC}"
echo -e "   后端日志: ${GREEN}logs/backend.log${NC}"
echo -e "   前端日志: ${GREEN}logs/frontend.log${NC}"
echo ""
echo -e "${YELLOW}💡 提示：${NC}"
echo -e "   按 ${RED}Ctrl+C${NC} 停止所有服务"
echo ""

# 等待所有后台任务
wait
