"""
策略加载器
"""
from strategies.base import strategy_manager
from strategies.trend_analysis import TrendAnalysisStrategy
from strategies.momentum_strategy import MomentumStrategy
from strategies.value_growth import ValueGrowthStrategy
from utils.logger import app_logger

def load_all_strategies():
    """加载所有内置策略"""
    try:
        # 注册趋势分析策略
        trend_strategy = TrendAnalysisStrategy()
        strategy_manager.register_strategy(trend_strategy)
        
        # 注册动量策略
        momentum_strategy = MomentumStrategy()
        strategy_manager.register_strategy(momentum_strategy)
        
        # 注册价值成长策略
        value_growth_strategy = ValueGrowthStrategy()
        strategy_manager.register_strategy(value_growth_strategy)
        
        app_logger.info(f"成功加载 {len(strategy_manager.list_strategies())} 个策略")
        app_logger.info(f"已加载策略: {', '.join(strategy_manager.list_strategies())}")
        
    except Exception as e:
        app_logger.error(f"加载策略失败: {e}")
        raise

if __name__ == "__main__":
    load_all_strategies()
