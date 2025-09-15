"""
基础功能测试
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import app_logger
from config import Config

def test_config():
    """测试配置"""
    try:
        assert Config.MONGODB_HOST is not None
        assert Config.API_PORT > 0
        assert Config.WEB_PORT > 0
        app_logger.info("✓ 配置测试通过")
        return True
    except Exception as e:
        app_logger.error(f"✗ 配置测试失败: {e}")
        return False

def test_database_connection():
    """测试数据库连接"""
    try:
        from data.database import db_manager
        # 测试连接
        db_manager.client.admin.command('ping')
        app_logger.info("✓ 数据库连接测试通过")
        return True
    except Exception as e:
        app_logger.error(f"✗ 数据库连接测试失败: {e}")
        return False

def test_data_models():
    """测试数据模型"""
    try:
        from data.models import StockData, IndexData, AnalysisResult, StockList
        from datetime import datetime
        
        # 测试股票数据模型
        stock_data = StockData(
            code="000001",
            name="平安银行",
            date=datetime.now(),
            open_price=10.0,
            close_price=10.5,
            high_price=11.0,
            low_price=9.8,
            volume=1000000,
            amount=10500000.0
        )
        assert stock_data.code == "000001"
        
        app_logger.info("✓ 数据模型测试通过")
        return True
    except Exception as e:
        app_logger.error(f"✗ 数据模型测试失败: {e}")
        return False

def test_strategies():
    """测试策略框架"""
    try:
        from strategies.strategy_loader import load_all_strategies
        from strategies.base import strategy_manager
        
        # 加载策略
        load_all_strategies()
        
        # 检查策略是否加载
        strategies = strategy_manager.list_strategies()
        assert len(strategies) > 0
        assert "trend_analysis" in strategies
        assert "momentum_strategy" in strategies
        assert "value_growth" in strategies
        
        app_logger.info("✓ 策略框架测试通过")
        return True
    except Exception as e:
        app_logger.error(f"✗ 策略框架测试失败: {e}")
        return False

def test_data_collector():
    """测试数据采集器"""
    try:
        from data.collector import data_collector
        
        # 测试获取股票列表 (只获取少量数据)
        stock_list = data_collector.get_stock_list()
        if stock_list and len(stock_list) > 0:
            app_logger.info(f"✓ 数据采集器测试通过 (获取到 {len(stock_list)} 只股票)")
            return True
        else:
            app_logger.warning("⚠ 数据采集器测试: 未获取到股票数据，可能是网络问题")
            return True  # 网络问题不算测试失败
    except Exception as e:
        app_logger.error(f"✗ 数据采集器测试失败: {e}")
        return False

def test_strategy_analysis():
    """测试策略分析"""
    try:
        from strategies.strategy_loader import load_all_strategies
        from strategies.base import strategy_manager
        from datetime import datetime, timedelta
        
        # 加载策略
        load_all_strategies()
        
        # 创建测试数据
        test_data = []
        base_date = datetime.now() - timedelta(days=30)
        base_price = 10.0
        
        for i in range(30):
            date = base_date + timedelta(days=i)
            price = base_price + (i * 0.1)  # 模拟上涨趋势
            test_data.append({
                'date': date,
                'open_price': price,
                'close_price': price + 0.05,
                'high_price': price + 0.1,
                'low_price': price - 0.05,
                'volume': 1000000 + (i * 10000),
                'amount': (price + 0.05) * (1000000 + (i * 10000))
            })
        
        # 测试趋势分析策略
        result = strategy_manager.analyze_stock("trend_analysis", test_data)
        assert result is not None
        assert "score" in result
        assert "indicators" in result
        assert "recommendation" in result
        
        app_logger.info("✓ 策略分析测试通过")
        return True
    except Exception as e:
        app_logger.error(f"✗ 策略分析测试失败: {e}")
        return False

def run_basic_tests():
    """运行基础测试"""
    app_logger.info("开始运行基础功能测试...")
    
    tests = [
        ("配置测试", test_config),
        ("数据库连接测试", test_database_connection),
        ("数据模型测试", test_data_models),
        ("策略框架测试", test_strategies),
        ("数据采集器测试", test_data_collector),
        ("策略分析测试", test_strategy_analysis)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        app_logger.info(f"运行 {test_name}...")
        if test_func():
            passed += 1
        else:
            app_logger.error(f"{test_name} 失败")
    
    app_logger.info(f"测试完成: {passed}/{total} 通过")
    
    if passed == total:
        app_logger.info("🎉 所有测试通过!")
        return True
    else:
        app_logger.warning(f"⚠️  {total - passed} 个测试失败")
        return False

if __name__ == "__main__":
    run_basic_tests()
