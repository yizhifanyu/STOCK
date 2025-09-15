"""
策略分析基础框架
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
import pandas as pd
import numpy as np

from utils.logger import app_logger

class BaseStrategy(ABC):
    """策略基类"""
    
    def __init__(self, name: str, config: Dict[str, Any] = None):
        self.name = name
        self.config = config or {}
        self.description = ""
        self.version = "1.0"
    
    @abstractmethod
    def analyze(self, stock_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        分析股票数据
        
        Args:
            stock_data: 股票历史数据列表
            
        Returns:
            分析结果字典，包含评分、指标等信息
        """
        pass
    
    def validate_data(self, stock_data: List[Dict[str, Any]]) -> bool:
        """验证数据有效性"""
        if not stock_data:
            return False
        
        required_fields = ['date', 'open_price', 'close_price', 'high_price', 'low_price', 'volume']
        for data in stock_data:
            for field in required_fields:
                if field not in data or data[field] is None:
                    return False
        
        return True
    
    def get_dataframe(self, stock_data: List[Dict[str, Any]]) -> pd.DataFrame:
        """将股票数据转换为DataFrame"""
        df = pd.DataFrame(stock_data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)
        return df
    
    def calculate_returns(self, df: pd.DataFrame) -> pd.Series:
        """计算收益率"""
        return df['close_price'].pct_change()
    
    def calculate_volatility(self, returns: pd.Series, window: int = 20) -> float:
        """计算波动率"""
        return returns.rolling(window=window).std().iloc[-1] if len(returns) >= window else 0.0
    
    def calculate_rsi(self, df: pd.DataFrame, window: int = 14) -> float:
        """计算RSI指标"""
        if len(df) < window + 1:
            return 50.0
        
        delta = df['close_price'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50.0
    
    def calculate_moving_average(self, df: pd.DataFrame, window: int) -> pd.Series:
        """计算移动平均线"""
        return df['close_price'].rolling(window=window).mean()
    
    def calculate_volume_ratio(self, df: pd.DataFrame, window: int = 20) -> float:
        """计算成交量比率"""
        if len(df) < window:
            return 1.0
        
        recent_volume = df['volume'].iloc[-1]
        avg_volume = df['volume'].rolling(window=window).mean().iloc[-1]
        
        return recent_volume / avg_volume if avg_volume > 0 else 1.0
    
    def get_trend_strength(self, df: pd.DataFrame, window: int = 20) -> float:
        """计算趋势强度"""
        if len(df) < window:
            return 0.0
        
        ma = self.calculate_moving_average(df, window)
        current_price = df['close_price'].iloc[-1]
        ma_value = ma.iloc[-1]
        
        if pd.isna(ma_value):
            return 0.0
        
        # 计算价格相对于移动平均线的位置
        trend_strength = (current_price - ma_value) / ma_value
        return trend_strength
    
    def calculate_max_gain(self, df: pd.DataFrame, window: int = None) -> float:
        """计算最大涨幅"""
        if window:
            prices = df['close_price'].tail(window)
        else:
            prices = df['close_price']
        
        if len(prices) < 2:
            return 0.0
        
        min_price = prices.min()
        max_price = prices.max()
        
        return (max_price - min_price) / min_price if min_price > 0 else 0.0
    
    def get_recommendation(self, score: float) -> str:
        """根据评分获取投资建议"""
        if score >= 80:
            return "强烈推荐"
        elif score >= 70:
            return "推荐"
        elif score >= 60:
            return "中性"
        elif score >= 50:
            return "观望"
        else:
            return "不推荐"
    
    def get_risk_level(self, volatility: float) -> str:
        """根据波动率获取风险等级"""
        if volatility <= 0.02:
            return "低风险"
        elif volatility <= 0.05:
            return "中低风险"
        elif volatility <= 0.08:
            return "中等风险"
        elif volatility <= 0.12:
            return "中高风险"
        else:
            return "高风险"

class StrategyManager:
    """策略管理器"""
    
    def __init__(self):
        self.strategies: Dict[str, BaseStrategy] = {}
        app_logger.info("策略管理器初始化完成")
    
    def register_strategy(self, strategy: BaseStrategy):
        """注册策略"""
        self.strategies[strategy.name] = strategy
        app_logger.info(f"注册策略: {strategy.name}")
    
    def unregister_strategy(self, strategy_name: str):
        """注销策略"""
        if strategy_name in self.strategies:
            del self.strategies[strategy_name]
            app_logger.info(f"注销策略: {strategy_name}")
    
    def get_strategy(self, strategy_name: str) -> Optional[BaseStrategy]:
        """获取策略"""
        return self.strategies.get(strategy_name)
    
    def list_strategies(self) -> List[str]:
        """列出所有策略"""
        return list(self.strategies.keys())
    
    def analyze_stock(self, strategy_name: str, stock_data: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """使用指定策略分析股票"""
        strategy = self.get_strategy(strategy_name)
        if not strategy:
            app_logger.error(f"策略 {strategy_name} 不存在")
            return None
        
        try:
            if not strategy.validate_data(stock_data):
                app_logger.error(f"股票数据验证失败")
                return None
            
            result = strategy.analyze(stock_data)
            result['strategy_name'] = strategy_name
            result['analysis_date'] = datetime.now()
            
            return result
        except Exception as e:
            app_logger.error(f"策略 {strategy_name} 分析失败: {e}")
            return None
    
    def analyze_stock_all_strategies(self, stock_data: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """使用所有策略分析股票"""
        results = {}
        
        for strategy_name in self.strategies:
            result = self.analyze_stock(strategy_name, stock_data)
            if result:
                results[strategy_name] = result
        
        return results

# 创建全局策略管理器实例
strategy_manager = StrategyManager()
