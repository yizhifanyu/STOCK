"""
Stock-Zen 配置文件
"""
import os
from typing import Dict, Any
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """系统配置类"""
    
    # MongoDB 配置
    MONGODB_HOST = os.getenv('MONGODB_HOST', 'localhost')
    MONGODB_PORT = int(os.getenv('MONGODB_PORT', 27017))
    MONGODB_DB = os.getenv('MONGODB_DB', 'stock_zen')
    MONGODB_URI = f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DB}"
    
    # API 配置
    API_HOST = os.getenv('API_HOST', '0.0.0.0')
    API_PORT = int(os.getenv('API_PORT', 5000))
    API_DEBUG = os.getenv('API_DEBUG', 'False').lower() == 'true'
    
    # Web 配置
    WEB_HOST = os.getenv('WEB_HOST', '0.0.0.0')
    WEB_PORT = int(os.getenv('WEB_PORT', 8050))
    WEB_DEBUG = os.getenv('WEB_DEBUG', 'False').lower() == 'true'
    
    # 数据采集配置
    DATA_COLLECTION_INTERVAL = int(os.getenv('DATA_COLLECTION_INTERVAL', 3600))  # 秒
    CONCURRENT_WORKERS = int(os.getenv('CONCURRENT_WORKERS', 10))
    DEFAULT_HISTORY_DAYS = int(os.getenv('DEFAULT_HISTORY_DAYS', 90))
    
    # 策略分析配置
    STRATEGY_CONFIG = {
        'trend_analysis': {
            'analysis_days': 30,
            'min_gain_threshold': 0.05,
            'tech_score_threshold': 60,
            'max_volatility': 0.3
        },
        'momentum_strategy': {
            'momentum_period': 20,
            'min_momentum_rate': 0.1,
            'rsi_range': (30, 70),
            'volume_ratio_threshold': 1.5
        },
        'value_growth': {
            'max_pe_ratio': 30,
            'min_turnover_rate': 0.01,
            'trend_strength_threshold': 0.6
        }
    }
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/stock_zen.log')
    
    @classmethod
    def get_strategy_config(cls, strategy_name: str) -> Dict[str, Any]:
        """获取策略配置"""
        return cls.STRATEGY_CONFIG.get(strategy_name, {})
    
    @classmethod
    def update_strategy_config(cls, strategy_name: str, config: Dict[str, Any]):
        """更新策略配置"""
        if strategy_name in cls.STRATEGY_CONFIG:
            cls.STRATEGY_CONFIG[strategy_name].update(config)
        else:
            cls.STRATEGY_CONFIG[strategy_name] = config
