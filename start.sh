#!/bin/bash

# Stock-Zen 启动脚本

echo "🚀 Stock-Zen 股票分析系统启动脚本"
echo "=================================="

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose 未安装，请先安装 Docker Compose"
    exit 1
fi

# 创建必要的目录
echo "📁 创建必要的目录..."
mkdir -p logs
mkdir -p mongo-init

# 复制环境配置文件
if [ ! -f .env ]; then
    echo "📝 创建环境配置文件..."
    cp .env.example .env
    echo "✅ 已创建 .env 文件，请根据需要修改配置"
fi

# 构建和启动服务
echo "🔨 构建Docker镜像..."
docker-compose build

echo "🚀 启动服务..."
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "🔍 检查服务状态..."
docker-compose ps

# 检查API服务
echo "🌐 检查API服务..."
if curl -s http://localhost:5000/health > /dev/null; then
    echo "✅ API服务运行正常"
else
    echo "❌ API服务启动失败"
fi

# 检查Web服务
echo "🌐 检查Web服务..."
if curl -s http://localhost:8050 > /dev/null; then
    echo "✅ Web服务运行正常"
else
    echo "❌ Web服务启动失败"
fi

echo ""
echo "🎉 Stock-Zen 启动完成!"
echo "=================================="
echo "📊 Web界面: http://localhost:8050"
echo "🔌 API接口: http://localhost:5000"
echo "📋 API健康检查: http://localhost:5000/health"
echo ""
echo "📖 使用说明:"
echo "  - 访问 Web界面进行股票分析"
echo "  - 使用 API接口进行数据查询"
echo "  - 查看日志: docker-compose logs -f"
echo "  - 停止服务: docker-compose down"
echo ""
echo "🔧 管理命令:"
echo "  docker-compose logs -f          # 查看日志"
echo "  docker-compose down             # 停止服务"
echo "  docker-compose restart          # 重启服务"
echo "  docker-compose exec api bash    # 进入API容器"
