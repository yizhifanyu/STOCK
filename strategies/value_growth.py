"""
价值成长策略
"""
from typing import Dict, Any, List
import pandas as pd
import numpy as np

from strategies.base import BaseStrategy
from config import Config
from utils.logger import app_logger

class ValueGrowthStrategy(BaseStrategy):
    """价值成长策略"""
    
    def __init__(self):
        config = Config.get_strategy_config('value_growth')
        super().__init__("value_growth", config)
        self.description = "寻找被低估但有成长潜力的股票"
        
        # 策略参数
        self.max_pe_ratio = config.get('max_pe_ratio', 30)
        self.min_turnover_rate = config.get('min_turnover_rate', 0.01)
        self.trend_strength_threshold = config.get('trend_strength_threshold', 0.6)
    
    def analyze(self, stock_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """执行价值成长分析"""
        try:
            df = self.get_dataframe(stock_data)
            
            # 获取最新数据进行估值分析
            if len(df) == 0:
                raise ValueError("无法获取股票数据")

            latest_data = df.iloc[-1]

            # 计算估值指标
            pe_ratio = latest_data.get('pe_ratio', 0) if 'pe_ratio' in latest_data else 0
            turnover_rate = latest_data.get('turnover_rate', 0) if 'turnover_rate' in latest_data else 0
            
            # 计算成长性指标
            growth_indicators = self._calculate_growth_indicators(df)
            
            # 计算价值指标
            value_indicators = self._calculate_value_indicators(df, pe_ratio)
            
            # 计算趋势强度
            trend_strength = self.get_trend_strength(df)
            
            # 计算波动率风险
            returns = self.calculate_returns(df)
            volatility = self.calculate_volatility(returns)
            
            # 计算综合技术评分
            technical_score = self._calculate_technical_score(df)
            
            # 计算最终评分
            final_score = self._calculate_value_growth_score(
                pe_ratio, turnover_rate, growth_indicators, 
                value_indicators, trend_strength, volatility, technical_score
            )
            
            # 生成分析结果
            result = {
                'score': round(final_score, 2),
                'indicators': {
                    'pe_ratio': round(pe_ratio, 2) if pe_ratio else None,
                    'turnover_rate': round(turnover_rate * 100, 2) if turnover_rate else None,
                    'growth_score': round(growth_indicators['growth_score'], 2),
                    'value_score': round(value_indicators['value_score'], 2),
                    'trend_strength': round(trend_strength, 4),
                    'volatility': round(volatility, 4),
                    'technical_score': round(technical_score, 2),
                    'price_trend': growth_indicators['price_trend'],
                    'volume_trend': growth_indicators['volume_trend']
                },
                'recommendation': self.get_recommendation(final_score),
                'risk_level': self.get_risk_level(volatility)
            }
            
            app_logger.info(f"价值成长分析完成，评分: {final_score}")
            return result
            
        except Exception as e:
            app_logger.error(f"价值成长分析失败: {e}")
            raise
    
    def _calculate_growth_indicators(self, df: pd.DataFrame) -> Dict[str, Any]:
        """计算成长性指标"""
        growth_score = 0
        
        # 价格成长性分析
        if len(df) >= 30:
            # 短期成长 (最近10天)
            short_term_growth = (df['close_price'].iloc[-1] - df['close_price'].iloc[-10]) / df['close_price'].iloc[-10]
            
            # 中期成长 (最近30天)
            medium_term_growth = (df['close_price'].iloc[-1] - df['close_price'].iloc[-30]) / df['close_price'].iloc[-30]
            
            # 价格趋势评分
            if short_term_growth > 0.05:
                growth_score += 20
            elif short_term_growth > 0:
                growth_score += 10
            
            if medium_term_growth > 0.1:
                growth_score += 20
            elif medium_term_growth > 0:
                growth_score += 10
            
            price_trend = "上升" if medium_term_growth > 0 else "下降"
        else:
            short_term_growth = 0
            medium_term_growth = 0
            price_trend = "数据不足"
        
        # 成交量成长性分析
        if len(df) >= 20:
            recent_volume = df['volume'].tail(10).mean()
            past_volume = df['volume'].head(10).mean()
            
            if past_volume > 0:
                volume_growth = (recent_volume - past_volume) / past_volume
                if volume_growth > 0.2:
                    growth_score += 15
                elif volume_growth > 0:
                    growth_score += 8
                
                volume_trend = "放量" if volume_growth > 0.1 else "缩量" if volume_growth < -0.1 else "平稳"
            else:
                volume_trend = "数据不足"
        else:
            volume_trend = "数据不足"
        
        return {
            'growth_score': growth_score,
            'short_term_growth': short_term_growth,
            'medium_term_growth': medium_term_growth,
            'price_trend': price_trend,
            'volume_trend': volume_trend
        }
    
    def _calculate_value_indicators(self, df: pd.DataFrame, pe_ratio: float) -> Dict[str, Any]:
        """计算价值指标"""
        value_score = 0
        
        # PE估值评分
        if pe_ratio and pe_ratio > 0:
            if pe_ratio <= 15:
                pe_score = 30  # 低估值
            elif pe_ratio <= 25:
                pe_score = 20  # 合理估值
            elif pe_ratio <= self.max_pe_ratio:
                pe_score = 10  # 偏高估值
            else:
                pe_score = 0   # 高估值
        else:
            pe_score = 15  # 无PE数据给中等分
        
        value_score += pe_score
        
        # 价格相对位置评分
        if len(df) >= 30:  # 改为30天，因为演示数据只有30天
            # 计算30天内的价格位置
            days_to_check = min(len(df), 60)
            price_high = df['high_price'].tail(days_to_check).max()
            price_low = df['low_price'].tail(days_to_check).min()
            current_price = df['close_price'].iloc[-1]

            if price_high > price_low:
                price_position = (current_price - price_low) / (price_high - price_low)

                # 价格在相对低位时给高分
                if price_position <= 0.3:
                    position_score = 20
                elif price_position <= 0.5:
                    position_score = 15
                elif price_position <= 0.7:
                    position_score = 10
                else:
                    position_score = 5
            else:
                position_score = 10
        else:
            position_score = 10
        
        value_score += position_score
        
        return {
            'value_score': value_score,
            'pe_score': pe_score,
            'position_score': position_score
        }
    
    def _calculate_technical_score(self, df: pd.DataFrame) -> float:
        """计算综合技术评分"""
        if len(df) < 20:
            return 50.0
        
        score = 0
        
        # RSI评分
        rsi = self.calculate_rsi(df)
        if 30 <= rsi <= 70:
            score += 25
        elif 20 <= rsi < 30 or 70 < rsi <= 80:
            score += 15
        else:
            score += 5
        
        # 移动平均线评分
        ma5 = self.calculate_moving_average(df, 5)
        ma20 = self.calculate_moving_average(df, 20)
        current_price = df['close_price'].iloc[-1]
        
        if len(ma5) > 0 and len(ma20) > 0:
            ma5_value = ma5.iloc[-1]
            ma20_value = ma20.iloc[-1]
            
            # 价格相对于均线的位置
            if current_price > ma5_value > ma20_value:
                score += 25
            elif current_price > ma5_value:
                score += 15
            elif current_price > ma20_value:
                score += 10
            else:
                score += 5
        
        # 成交量评分
        volume_ratio = self.calculate_volume_ratio(df)
        if volume_ratio > 1.5:
            score += 25
        elif volume_ratio > 1.2:
            score += 20
        elif volume_ratio > 1.0:
            score += 15
        else:
            score += 10
        
        # 波动率评分
        returns = self.calculate_returns(df)
        volatility = self.calculate_volatility(returns)
        if 0.01 <= volatility <= 0.05:
            score += 25
        elif volatility <= 0.08:
            score += 15
        else:
            score += 5
        
        return score
    
    def _calculate_value_growth_score(self, pe_ratio: float, turnover_rate: float,
                                    growth_indicators: Dict, value_indicators: Dict,
                                    trend_strength: float, volatility: float,
                                    technical_score: float) -> float:
        """计算价值成长综合评分"""
        score = 0
        
        # 价值评分权重 (0-30分)
        value_weight = value_indicators['value_score'] * 0.6
        score += value_weight
        
        # 成长评分权重 (0-25分)
        growth_weight = growth_indicators['growth_score'] * 0.5
        score += growth_weight
        
        # 技术评分权重 (0-25分)
        tech_weight = technical_score * 0.25
        score += tech_weight
        
        # 趋势强度评分 (0-10分)
        if trend_strength >= self.trend_strength_threshold:
            trend_score = 10
        elif trend_strength > 0:
            trend_score = trend_strength * 15
        else:
            trend_score = 0
        score += trend_score
        
        # 活跃度评分 (0-10分)
        if turnover_rate and turnover_rate >= self.min_turnover_rate:
            activity_score = min(turnover_rate * 500, 10)
        else:
            activity_score = 0
        score += activity_score
        
        # 风险调整 - 波动率过高扣分
        if volatility > 0.1:
            risk_penalty = (volatility - 0.1) * 50
            score -= risk_penalty
        
        # PE过高扣分
        if pe_ratio and pe_ratio > self.max_pe_ratio:
            pe_penalty = (pe_ratio - self.max_pe_ratio) * 0.5
            score -= pe_penalty
        
        # 确保评分在0-100范围内
        return max(0, min(100, score))
