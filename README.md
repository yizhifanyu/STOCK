# Stock-Zen 股票分析系统

一个基于Python的智能股票数据采集和分析系统，提供多种分析策略和Web界面展示。

## 功能特性

### 📊 数据采集模块
- **多源数据获取**: 集成AkShare数据源，支持A股股票和指数数据
- **历史数据采集**: 支持指定时间范围的历史数据获取
- **实时数据更新**: 获取实时行情数据
- **并发采集优化**: 使用线程池提高采集效率
- **数据质量保证**: 自动过滤ST股票和异常数据

### 🧠 智能策略分析系统
- **可扩展架构**: 基于BaseStrategy的策略框架
- **内置策略**:
  - 趋势分析策略: 基于涨势和影响因子的综合分析
  - 动量策略: 捕捉强势股票的持续上涨动能
  - 价值成长策略: 寻找被低估但有成长潜力的股票
- **高级分析工具**: 趋势分析器、影响因子分析器

### 🌐 Web界面和API
- **RESTful API**: 提供完整的数据查询和分析接口
- **Web界面**: 基于Dash的交互式数据展示
- **实时图表**: K线图和技术指标可视化

## 系统架构

```
Stock-Zen/
├── api/                # API服务模块
├── web/                # Web界面模块
├── data/               # 数据模块
│   ├── models.py       # 数据模型
│   ├── database.py     # 数据库操作
│   └── collector.py    # 数据采集
├── strategies/         # 策略分析模块
│   ├── base.py         # 策略基类
│   ├── trend_analysis.py
│   ├── momentum_strategy.py
│   └── value_growth.py
├── utils/              # 工具模块
├── tests/              # 测试模块
├── config.py           # 配置文件
├── main.py             # 主程序入口
└── docker-compose.yml  # Docker部署配置
```

## 快速开始

### 方式一: Docker部署 (推荐)

1. **克隆项目**
```bash
git clone <repository-url>
cd stock-zen
```

2. **启动服务**
```bash
docker-compose up -d
```

3. **访问服务**
- Web界面: http://localhost:8050
- API文档: http://localhost:5000/health

### 方式二: 本地部署

1. **安装依赖**
```bash
pip install -r requirements.txt
```

2. **配置环境**
```bash
cp .env.example .env
# 编辑 .env 文件配置数据库等参数
```

3. **启动MongoDB**
```bash
# 使用Docker启动MongoDB
docker run -d --name mongodb -p 27017:27017 mongo:6.0
```

4. **运行服务**
```bash
# 启动API服务
python main.py api

# 启动Web界面 (新终端)
python main.py web
```

## 使用指南

### 命令行工具

```bash
# 数据采集
python main.py collect

# 分析股票
python main.py analyze --stock 000001 --strategy trend_analysis

# 运行测试
python main.py test
```

### API接口

#### 获取股票列表
```bash
curl http://localhost:5000/api/stocks
```

#### 获取股票数据
```bash
curl http://localhost:5000/api/stocks/000001/data?days=30
```

#### 分析股票
```bash
curl -X POST http://localhost:5000/api/stocks/000001/analyze \
  -H "Content-Type: application/json" \
  -d '{"strategy": "trend_analysis", "days": 30}'
```

#### 使用所有策略分析
```bash
curl -X POST http://localhost:5000/api/stocks/000001/analyze/all \
  -H "Content-Type: application/json" \
  -d '{"days": 30}'
```

### Web界面使用

1. 访问 http://localhost:8050
2. 输入股票代码 (如: 000001)
3. 选择分析策略
4. 点击"开始分析"查看结果
5. 查看K线图和技术指标

## 配置说明

主要配置项在 `config.py` 中:

```python
# MongoDB配置
MONGODB_HOST = 'localhost'
MONGODB_PORT = 27017
MONGODB_DB = 'stock_zen'

# API配置
API_HOST = '0.0.0.0'
API_PORT = 5000

# Web配置
WEB_HOST = '0.0.0.0'
WEB_PORT = 8050

# 策略配置
STRATEGY_CONFIG = {
    'trend_analysis': {
        'analysis_days': 30,
        'min_gain_threshold': 0.05,
        'tech_score_threshold': 60,
        'max_volatility': 0.3
    }
}
```

## 开发指南

### 添加新策略

1. 继承 `BaseStrategy` 类
2. 实现 `analyze` 方法
3. 在 `strategy_loader.py` 中注册策略

```python
from strategies.base import BaseStrategy

class MyStrategy(BaseStrategy):
    def __init__(self):
        super().__init__("my_strategy")
    
    def analyze(self, stock_data):
        # 实现分析逻辑
        return {
            'score': 75.0,
            'indicators': {},
            'recommendation': '推荐',
            'risk_level': '中等风险'
        }
```

### 运行测试

```bash
python main.py test
```

## 技术栈

- **后端**: Python, Flask, MongoDB
- **前端**: Dash, Plotly, Bootstrap
- **数据源**: AkShare
- **部署**: Docker, Docker Compose
- **数据库**: MongoDB
- **日志**: Loguru

## 注意事项

1. **数据源限制**: AkShare有API调用频率限制，建议合理控制并发数量
2. **数据质量**: 系统会自动过滤ST股票和异常数据
3. **网络依赖**: 数据采集需要稳定的网络连接
4. **存储空间**: 历史数据会占用较多存储空间，建议定期清理

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request来改进项目。

## 联系方式

如有问题，请提交Issue或联系开发团队。
