#!/usr/bin/env python3
"""
Stock-Zen 演示脚本 - 不依赖数据库的功能演示
"""
import sys
from datetime import datetime, timedelta
import pandas as pd

from utils.logger import app_logger
from strategies.strategy_loader import load_all_strategies
from strategies.base import strategy_manager

def create_demo_data():
    """创建演示数据"""
    app_logger.info("创建演示股票数据...")
    
    # 创建30天的模拟股票数据
    data = []
    base_date = datetime.now() - timedelta(days=30)
    base_price = 10.0
    
    for i in range(30):
        date = base_date + timedelta(days=i)
        
        # 模拟价格波动 - 整体上涨趋势
        price_change = 0.02 + (i * 0.005)  # 逐渐增加的涨幅
        if i % 7 == 0:  # 每周有一次小幅回调
            price_change = -0.01
        
        open_price = base_price + (i * 0.1)
        close_price = open_price * (1 + price_change)
        high_price = max(open_price, close_price) * 1.02
        low_price = min(open_price, close_price) * 0.98
        
        # 模拟成交量 - 上涨时放量
        base_volume = 1000000
        volume_multiplier = 1.5 if price_change > 0 else 0.8
        volume = int(base_volume * volume_multiplier * (1 + i * 0.1))
        
        data.append({
            'date': date,
            'open_price': round(open_price, 2),
            'close_price': round(close_price, 2),
            'high_price': round(high_price, 2),
            'low_price': round(low_price, 2),
            'volume': volume,
            'amount': round(close_price * volume, 2),
            'turnover_rate': round(0.02 + (i * 0.001), 4),
            'pe_ratio': round(15 + (i * 0.2), 2)
        })
        
        base_price = close_price
    
    app_logger.info(f"创建了 {len(data)} 天的演示数据")
    return data

def demo_strategy_analysis():
    """演示策略分析功能"""
    app_logger.info("=== Stock-Zen 策略分析演示 ===")
    
    # 加载策略
    load_all_strategies()
    
    # 创建演示数据
    demo_data = create_demo_data()
    
    # 显示数据概览
    df = pd.DataFrame(demo_data)
    app_logger.info(f"数据时间范围: {df['date'].min().strftime('%Y-%m-%d')} 到 {df['date'].max().strftime('%Y-%m-%d')}")
    app_logger.info(f"价格范围: {df['close_price'].min():.2f} - {df['close_price'].max():.2f}")
    app_logger.info(f"总涨幅: {((df['close_price'].iloc[-1] / df['close_price'].iloc[0]) - 1) * 100:.2f}%")
    
    print("\n" + "="*60)
    print("📊 Stock-Zen 策略分析结果")
    print("="*60)
    
    # 使用所有策略分析
    strategies = strategy_manager.list_strategies()
    
    for strategy_name in strategies:
        try:
            print(f"\n🔍 {strategy_name.upper()} 策略分析:")
            print("-" * 40)
            
            result = strategy_manager.analyze_stock(strategy_name, demo_data)
            
            if result:
                # 显示主要结果
                print(f"📈 综合评分: {result['score']:.1f}/100")
                print(f"💡 投资建议: {result['recommendation']}")
                print(f"⚠️  风险等级: {result['risk_level']}")
                
                # 显示关键指标
                print(f"\n📋 关键指标:")
                indicators = result['indicators']
                
                if strategy_name == 'trend_analysis':
                    print(f"  • 涨幅百分比: {indicators.get('gain_percentage', 0):.2f}%")
                    print(f"  • 技术评分: {indicators.get('technical_score', 0):.1f}")
                    print(f"  • 波动率: {indicators.get('volatility', 0):.4f}")
                    print(f"  • 活跃度评分: {indicators.get('activity_score', 0):.1f}")
                
                elif strategy_name == 'momentum_strategy':
                    print(f"  • 动量指标: {indicators.get('momentum_indicator', 0):.4f}")
                    print(f"  • RSI: {indicators.get('rsi', 0):.1f}")
                    print(f"  • 成交量比率: {indicators.get('volume_ratio', 0):.2f}")
                    print(f"  • 动能强度: {indicators.get('momentum_strength', 0):.1f}")
                
                elif strategy_name == 'value_growth':
                    print(f"  • PE比率: {indicators.get('pe_ratio', 'N/A')}")
                    print(f"  • 成长评分: {indicators.get('growth_score', 0):.1f}")
                    print(f"  • 价值评分: {indicators.get('value_score', 0):.1f}")
                    print(f"  • 趋势强度: {indicators.get('trend_strength', 0):.4f}")
                
            else:
                print("❌ 分析失败")
                
        except Exception as e:
            print(f"❌ {strategy_name} 策略分析出错: {e}")
    
    print("\n" + "="*60)
    print("✅ 演示完成!")
    print("="*60)
    
    # 显示使用说明
    print(f"\n📖 使用说明:")
    print(f"1. 本演示使用模拟数据展示分析功能")
    print(f"2. 实际使用时需要启动MongoDB数据库")
    print(f"3. 可以通过API接口或Web界面进行分析")
    print(f"4. 支持实时数据采集和历史数据分析")

def demo_data_structure():
    """演示数据结构"""
    app_logger.info("=== 数据结构演示 ===")
    
    demo_data = create_demo_data()
    
    print("\n📋 股票数据结构示例:")
    print("-" * 40)
    
    # 显示前3条数据
    for i, data in enumerate(demo_data[:3]):
        print(f"\n第 {i+1} 天数据:")
        for key, value in data.items():
            if key == 'date':
                print(f"  {key}: {value.strftime('%Y-%m-%d')}")
            else:
                print(f"  {key}: {value}")
    
    print(f"\n... (共 {len(demo_data)} 天数据)")

if __name__ == "__main__":
    try:
        if len(sys.argv) > 1 and sys.argv[1] == "data":
            demo_data_structure()
        else:
            demo_strategy_analysis()
    except KeyboardInterrupt:
        print("\n\n👋 演示已停止")
    except Exception as e:
        app_logger.error(f"演示过程中发生错误: {e}")
        print(f"\n❌ 演示失败: {e}")
