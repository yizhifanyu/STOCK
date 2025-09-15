#!/usr/bin/env python3
"""
Stock-Zen 主程序入口
"""
import argparse
import sys
import time
from datetime import datetime

from utils.logger import app_logger
from config import Config

def run_api_server():
    """运行API服务器"""
    try:
        from api.app import create_app
        app = create_app()
        app_logger.info(f"启动API服务器: http://{Config.API_HOST}:{Config.API_PORT}")
        app.run(
            host=Config.API_HOST,
            port=Config.API_PORT,
            debug=Config.API_DEBUG
        )
    except Exception as e:
        app_logger.error(f"API服务器启动失败: {e}")
        sys.exit(1)

def run_web_server():
    """运行Web服务器"""
    try:
        from web.app import app
        app_logger.info(f"启动Web服务器: http://{Config.WEB_HOST}:{Config.WEB_PORT}")
        app.run_server(
            host=Config.WEB_HOST,
            port=Config.WEB_PORT,
            debug=Config.WEB_DEBUG
        )
    except Exception as e:
        app_logger.error(f"Web服务器启动失败: {e}")
        sys.exit(1)

def collect_data():
    """数据采集"""
    try:
        from data.collector import data_collector
        from data.database import db_manager
        
        app_logger.info("开始数据采集...")
        
        # 更新股票列表
        app_logger.info("更新股票列表...")
        stock_list = data_collector.get_stock_list()
        if stock_list:
            db_manager.save_stock_list(stock_list)
            app_logger.info(f"成功更新 {len(stock_list)} 只股票")
        
        # 采集指数数据
        app_logger.info("采集指数数据...")
        data_collector.collect_all_indexes()
        
        # 采集实时股票数据
        app_logger.info("采集实时股票数据...")
        active_stocks = db_manager.get_active_stocks()
        codes = [stock['code'] for stock in active_stocks[:50]]  # 限制数量
        
        realtime_data = data_collector.get_realtime_stock_data(codes)
        if realtime_data:
            db_manager.save_stock_data(realtime_data)
            app_logger.info(f"成功采集 {len(realtime_data)} 只股票实时数据")
        
        app_logger.info("数据采集完成")
        
    except Exception as e:
        app_logger.error(f"数据采集失败: {e}")
        sys.exit(1)

def analyze_stock(stock_code, strategy="all"):
    """分析股票"""
    try:
        from data.database import db_manager
        from strategies.base import strategy_manager
        from strategies.strategy_loader import load_all_strategies
        from datetime import timedelta
        
        # 加载策略
        load_all_strategies()
        
        app_logger.info(f"开始分析股票 {stock_code}...")
        
        # 获取股票数据
        start_date = datetime.now() - timedelta(days=30)
        stock_data = db_manager.get_stock_data(stock_code, start_date)
        
        if not stock_data:
            app_logger.error(f"未找到股票 {stock_code} 的数据")
            return
        
        # 执行分析
        if strategy == "all":
            results = strategy_manager.analyze_stock_all_strategies(stock_data)
            for strategy_name, result in results.items():
                print(f"\n=== {strategy_name} ===")
                print(f"评分: {result['score']:.2f}")
                print(f"推荐: {result['recommendation']}")
                print(f"风险: {result['risk_level']}")
                print("指标:", result['indicators'])
        else:
            result = strategy_manager.analyze_stock(strategy, stock_data)
            if result:
                print(f"\n=== {strategy} ===")
                print(f"评分: {result['score']:.2f}")
                print(f"推荐: {result['recommendation']}")
                print(f"风险: {result['risk_level']}")
                print("指标:", result['indicators'])
            else:
                app_logger.error(f"分析失败")
        
    except Exception as e:
        app_logger.error(f"股票分析失败: {e}")
        sys.exit(1)

def test_system():
    """测试系统功能"""
    try:
        from tests.test_basic import run_basic_tests
        app_logger.info("开始系统测试...")
        run_basic_tests()
        app_logger.info("系统测试完成")
    except Exception as e:
        app_logger.error(f"系统测试失败: {e}")
        sys.exit(1)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="Stock-Zen 股票分析系统")
    parser.add_argument("command", choices=["api", "web", "collect", "analyze", "test"], 
                       help="运行模式")
    parser.add_argument("--stock", help="股票代码 (用于analyze命令)")
    parser.add_argument("--strategy", default="all", 
                       choices=["trend_analysis", "momentum_strategy", "value_growth", "all"],
                       help="分析策略 (用于analyze命令)")
    
    args = parser.parse_args()
    
    app_logger.info(f"Stock-Zen 启动 - 模式: {args.command}")
    
    if args.command == "api":
        run_api_server()
    elif args.command == "web":
        run_web_server()
    elif args.command == "collect":
        collect_data()
    elif args.command == "analyze":
        if not args.stock:
            print("错误: analyze命令需要指定 --stock 参数")
            sys.exit(1)
        analyze_stock(args.stock, args.strategy)
    elif args.command == "test":
        test_system()

if __name__ == "__main__":
    main()
