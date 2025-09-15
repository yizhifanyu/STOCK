"""
动量策略
"""
from typing import Dict, Any, List
import pandas as pd
import numpy as np

from strategies.base import BaseStrategy
from config import Config
from utils.logger import app_logger

class MomentumStrategy(BaseStrategy):
    """动量策略"""
    
    def __init__(self):
        config = Config.get_strategy_config('momentum_strategy')
        super().__init__("momentum_strategy", config)
        self.description = "捕捉强势股票的持续上涨动能"
        
        # 策略参数
        self.momentum_period = config.get('momentum_period', 20)
        self.min_momentum_rate = config.get('min_momentum_rate', 0.1)
        self.rsi_range = config.get('rsi_range', (30, 70))
        self.volume_ratio_threshold = config.get('volume_ratio_threshold', 1.5)
    
    def analyze(self, stock_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """执行动量分析"""
        try:
            df = self.get_dataframe(stock_data)
            
            # 计算动量指标
            momentum_indicator = self._calculate_momentum(df)
            rsi = self.calculate_rsi(df)
            volume_ratio = self.calculate_volume_ratio(df)
            
            # 计算动能强度
            momentum_strength = self._calculate_momentum_strength(df)
            
            # 计算价格动量
            price_momentum = self._calculate_price_momentum(df)
            
            # 计算成交量动量
            volume_momentum = self._calculate_volume_momentum(df)
            
            # 计算综合评分
            final_score = self._calculate_momentum_score(
                momentum_indicator, rsi, volume_ratio, 
                momentum_strength, price_momentum, volume_momentum
            )
            
            # 生成分析结果
            result = {
                'score': round(final_score, 2),
                'indicators': {
                    'momentum_indicator': round(momentum_indicator, 4),
                    'rsi': round(rsi, 2),
                    'volume_ratio': round(volume_ratio, 2),
                    'momentum_strength': round(momentum_strength, 2),
                    'price_momentum': round(price_momentum, 4),
                    'volume_momentum': round(volume_momentum, 2)
                },
                'recommendation': self.get_recommendation(final_score),
                'risk_level': self._get_momentum_risk_level(momentum_indicator, rsi)
            }
            
            app_logger.info(f"动量分析完成，评分: {final_score}")
            return result
            
        except Exception as e:
            app_logger.error(f"动量分析失败: {e}")
            raise
    
    def _calculate_momentum(self, df: pd.DataFrame) -> float:
        """计算动量指标"""
        if len(df) < self.momentum_period + 1:
            return 0.0
        
        current_price = df['close_price'].iloc[-1]
        past_price = df['close_price'].iloc[-(self.momentum_period + 1)]
        
        momentum = (current_price - past_price) / past_price
        return momentum
    
    def _calculate_momentum_strength(self, df: pd.DataFrame) -> float:
        """计算动能强度评级"""
        if len(df) < 10:
            return 0.0
        
        # 计算短期和长期移动平均线
        ma_short = self.calculate_moving_average(df, 5)
        ma_long = self.calculate_moving_average(df, 20)
        
        if len(ma_short) < 5 or len(ma_long) < 5:
            return 0.0
        
        # 计算均线强度
        ma_strength = 0
        current_price = df['close_price'].iloc[-1]
        
        # 价格相对于短期均线的位置
        if current_price > ma_short.iloc[-1]:
            ma_strength += 25
        
        # 短期均线相对于长期均线的位置
        if ma_short.iloc[-1] > ma_long.iloc[-1]:
            ma_strength += 25
        
        # 均线趋势方向
        if len(ma_short) >= 3:
            if ma_short.iloc[-1] > ma_short.iloc[-3]:
                ma_strength += 25
        
        if len(ma_long) >= 5:
            if ma_long.iloc[-1] > ma_long.iloc[-5]:
                ma_strength += 25
        
        return ma_strength
    
    def _calculate_price_momentum(self, df: pd.DataFrame) -> float:
        """计算价格动量"""
        if len(df) < 5:
            return 0.0
        
        # 计算连续上涨天数的权重
        consecutive_gains = 0
        for i in range(len(df) - 1, 0, -1):
            if df['close_price'].iloc[i] > df['close_price'].iloc[i-1]:
                consecutive_gains += 1
            else:
                break
        
        # 计算近期涨幅
        recent_gain = (df['close_price'].iloc[-1] - df['close_price'].iloc[-5]) / df['close_price'].iloc[-5]
        
        # 综合价格动量
        price_momentum = recent_gain + (consecutive_gains * 0.01)
        return price_momentum
    
    def _calculate_volume_momentum(self, df: pd.DataFrame) -> float:
        """计算成交量动量"""
        if len(df) < 10:
            return 0.0
        
        # 计算成交量趋势
        recent_volume = df['volume'].tail(5).mean()
        past_volume = df['volume'].head(5).mean()
        
        if past_volume > 0:
            volume_trend = (recent_volume - past_volume) / past_volume
        else:
            volume_trend = 0.0
        
        # 计算成交量放大倍数
        current_volume = df['volume'].iloc[-1]
        avg_volume = df['volume'].mean()
        
        if avg_volume > 0:
            volume_amplification = current_volume / avg_volume
        else:
            volume_amplification = 1.0
        
        # 综合成交量动量评分
        volume_score = 0
        
        # 成交量趋势评分
        if volume_trend > 0.2:
            volume_score += 40
        elif volume_trend > 0.1:
            volume_score += 30
        elif volume_trend > 0:
            volume_score += 20
        else:
            volume_score += 10
        
        # 成交量放大评分
        if volume_amplification > 2.0:
            volume_score += 30
        elif volume_amplification > 1.5:
            volume_score += 20
        elif volume_amplification > 1.0:
            volume_score += 10
        
        return min(volume_score, 100)
    
    def _calculate_momentum_score(self, momentum_indicator: float, rsi: float, 
                                volume_ratio: float, momentum_strength: float,
                                price_momentum: float, volume_momentum: float) -> float:
        """计算动量综合评分"""
        score = 0
        
        # 动量指标评分 (0-30分)
        if momentum_indicator >= self.min_momentum_rate:
            momentum_score = min(momentum_indicator * 150, 30)
        else:
            momentum_score = max(momentum_indicator * 100, -15)
        score += momentum_score
        
        # RSI评分 (0-20分) - 动量策略偏好RSI在合理范围内
        rsi_min, rsi_max = self.rsi_range
        if rsi_min <= rsi <= rsi_max:
            rsi_score = 20
        elif rsi < rsi_min:
            rsi_score = 15  # 超卖可能反弹
        else:
            rsi_score = 5   # 超买风险较高
        score += rsi_score
        
        # 成交量比率评分 (0-20分)
        if volume_ratio >= self.volume_ratio_threshold:
            volume_score = min((volume_ratio - 1) * 20, 20)
        else:
            volume_score = volume_ratio * 10
        score += volume_score
        
        # 动能强度评分 (0-15分)
        strength_score = momentum_strength * 0.15
        score += strength_score
        
        # 价格动量评分 (0-10分)
        if price_momentum > 0:
            price_score = min(price_momentum * 50, 10)
        else:
            price_score = max(price_momentum * 20, -5)
        score += price_score
        
        # 成交量动量评分 (0-5分)
        vol_momentum_score = volume_momentum * 0.05
        score += vol_momentum_score
        
        # 确保评分在0-100范围内
        return max(0, min(100, score))
    
    def _get_momentum_risk_level(self, momentum_indicator: float, rsi: float) -> str:
        """获取动量策略风险等级"""
        if rsi > 80 or momentum_indicator > 0.3:
            return "高风险"
        elif rsi > 70 or momentum_indicator > 0.2:
            return "中高风险"
        elif rsi < 30:
            return "中低风险"
        else:
            return "中等风险"
