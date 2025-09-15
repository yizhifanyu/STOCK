"""
趋势分析策略
"""
from typing import Dict, Any, List
import pandas as pd
import numpy as np

from strategies.base import BaseStrategy
from config import Config
from utils.logger import app_logger

class TrendAnalysisStrategy(BaseStrategy):
    """趋势分析策略"""
    
    def __init__(self):
        config = Config.get_strategy_config('trend_analysis')
        super().__init__("trend_analysis", config)
        self.description = "基于涨势和影响因子的综合趋势分析"
        
        # 策略参数
        self.analysis_days = config.get('analysis_days', 30)
        self.min_gain_threshold = config.get('min_gain_threshold', 0.05)
        self.tech_score_threshold = config.get('tech_score_threshold', 60)
        self.max_volatility = config.get('max_volatility', 0.3)
    
    def analyze(self, stock_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """执行趋势分析"""
        try:
            df = self.get_dataframe(stock_data)
            
            # 限制分析天数
            if len(df) > self.analysis_days:
                df = df.tail(self.analysis_days)
            
            # 计算基础指标
            returns = self.calculate_returns(df)
            volatility = self.calculate_volatility(returns)
            rsi = self.calculate_rsi(df)
            trend_strength = self.get_trend_strength(df)
            max_gain = self.calculate_max_gain(df)
            volume_ratio = self.calculate_volume_ratio(df)
            
            # 计算涨幅百分比
            if len(df) >= 2:
                gain_percentage = (df['close_price'].iloc[-1] - df['close_price'].iloc[0]) / df['close_price'].iloc[0]
            else:
                gain_percentage = 0.0
            
            # 计算活跃度评分
            activity_score = self._calculate_activity_score(df, volume_ratio)
            
            # 计算技术评分
            tech_score = self._calculate_technical_score(rsi, trend_strength, volatility, max_gain)
            
            # 计算综合评分
            final_score = self._calculate_final_score(
                gain_percentage, tech_score, volatility, activity_score
            )
            
            # 生成分析结果
            result = {
                'score': round(final_score, 2),
                'indicators': {
                    'gain_percentage': round(gain_percentage * 100, 2),
                    'technical_score': round(tech_score, 2),
                    'volatility': round(volatility, 4),
                    'activity_score': round(activity_score, 2),
                    'rsi': round(rsi, 2),
                    'trend_strength': round(trend_strength, 4),
                    'max_gain': round(max_gain * 100, 2),
                    'volume_ratio': round(volume_ratio, 2)
                },
                'recommendation': self.get_recommendation(final_score),
                'risk_level': self.get_risk_level(volatility)
            }
            
            app_logger.info(f"趋势分析完成，评分: {final_score}")
            return result
            
        except Exception as e:
            app_logger.error(f"趋势分析失败: {e}")
            raise
    
    def _calculate_activity_score(self, df: pd.DataFrame, volume_ratio: float) -> float:
        """计算活跃度评分"""
        # 基于成交量比率和价格波动计算活跃度
        price_volatility = df['close_price'].std() / df['close_price'].mean() if len(df) > 1 else 0
        
        # 成交量活跃度 (0-50分)
        volume_score = min(volume_ratio * 25, 50)
        
        # 价格波动活跃度 (0-50分)
        volatility_score = min(price_volatility * 1000, 50)
        
        return volume_score + volatility_score
    
    def _calculate_technical_score(self, rsi: float, trend_strength: float, 
                                 volatility: float, max_gain: float) -> float:
        """计算技术评分"""
        score = 0
        
        # RSI评分 (0-25分)
        if 30 <= rsi <= 70:
            rsi_score = 25
        elif 20 <= rsi < 30 or 70 < rsi <= 80:
            rsi_score = 15
        else:
            rsi_score = 5
        score += rsi_score
        
        # 趋势强度评分 (0-25分)
        if trend_strength > 0.1:
            trend_score = 25
        elif trend_strength > 0.05:
            trend_score = 20
        elif trend_strength > 0:
            trend_score = 15
        elif trend_strength > -0.05:
            trend_score = 10
        else:
            trend_score = 5
        score += trend_score
        
        # 波动率评分 (0-25分) - 适度波动最好
        if 0.02 <= volatility <= 0.05:
            volatility_score = 25
        elif 0.01 <= volatility < 0.02 or 0.05 < volatility <= 0.08:
            volatility_score = 20
        elif volatility <= 0.01 or 0.08 < volatility <= 0.12:
            volatility_score = 15
        else:
            volatility_score = 5
        score += volatility_score
        
        # 最大涨幅评分 (0-25分)
        if max_gain > 0.2:
            gain_score = 25
        elif max_gain > 0.15:
            gain_score = 20
        elif max_gain > 0.1:
            gain_score = 15
        elif max_gain > 0.05:
            gain_score = 10
        else:
            gain_score = 5
        score += gain_score
        
        return score
    
    def _calculate_final_score(self, gain_percentage: float, tech_score: float, 
                             volatility: float, activity_score: float) -> float:
        """计算最终评分"""
        score = 0
        
        # 涨幅评分 (0-40分)
        if gain_percentage >= self.min_gain_threshold:
            gain_score = min(gain_percentage * 200, 40)
        else:
            gain_score = max(gain_percentage * 100, -20)  # 负涨幅扣分
        score += gain_score
        
        # 技术评分权重 (0-30分)
        tech_weight = tech_score * 0.3
        score += tech_weight
        
        # 活跃度评分权重 (0-20分)
        activity_weight = min(activity_score * 0.2, 20)
        score += activity_weight
        
        # 风险调整 (0-10分)
        if volatility <= self.max_volatility:
            risk_adjustment = 10 - (volatility / self.max_volatility) * 5
        else:
            risk_adjustment = 0  # 超过最大波动率不加分
        score += risk_adjustment
        
        # 确保评分在0-100范围内
        return max(0, min(100, score))
