"""
Flask API 应用
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import json

from config import Config
from utils.logger import app_logger
from data.database import db_manager
from data.collector import data_collector
from strategies.base import strategy_manager
from strategies.strategy_loader import load_all_strategies
from data.models import AnalysisResult

def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    CORS(app)  # 启用跨域支持
    
    # 加载策略
    load_all_strategies()
    
    @app.route('/health', methods=['GET'])
    def health_check():
        """健康检查"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0'
        })
    
    @app.route('/api/stocks', methods=['GET'])
    def get_stocks():
        """获取股票列表"""
        try:
            stocks = db_manager.get_active_stocks()
            return jsonify({
                'success': True,
                'data': stocks,
                'count': len(stocks)
            })
        except Exception as e:
            app_logger.error(f"获取股票列表失败: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/stocks/<stock_code>/data', methods=['GET'])
    def get_stock_data(stock_code: str):
        """获取股票历史数据"""
        try:
            # 获取查询参数
            days = request.args.get('days', 30, type=int)
            start_date = datetime.now() - timedelta(days=days)
            
            stock_data = db_manager.get_stock_data(stock_code, start_date)
            
            return jsonify({
                'success': True,
                'data': stock_data,
                'count': len(stock_data),
                'stock_code': stock_code
            })
        except Exception as e:
            app_logger.error(f"获取股票数据失败: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/stocks/<stock_code>/latest', methods=['GET'])
    def get_latest_stock_data(stock_code: str):
        """获取最新股票数据"""
        try:
            latest_data = db_manager.get_latest_stock_data(stock_code)
            
            if not latest_data:
                return jsonify({
                    'success': False,
                    'error': '未找到股票数据'
                }), 404
            
            return jsonify({
                'success': True,
                'data': latest_data,
                'stock_code': stock_code
            })
        except Exception as e:
            app_logger.error(f"获取最新股票数据失败: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/stocks/<stock_code>/analyze', methods=['POST'])
    def analyze_stock(stock_code: str):
        """分析股票"""
        try:
            # 获取请求参数
            data = request.get_json() or {}
            strategy_name = data.get('strategy', 'trend_analysis')
            days = data.get('days', 30)
            
            # 获取股票数据
            start_date = datetime.now() - timedelta(days=days)
            stock_data = db_manager.get_stock_data(stock_code, start_date)
            
            if not stock_data:
                return jsonify({
                    'success': False,
                    'error': '未找到股票数据'
                }), 404
            
            # 执行分析
            result = strategy_manager.analyze_stock(strategy_name, stock_data)
            
            if not result:
                return jsonify({
                    'success': False,
                    'error': '分析失败'
                }), 500
            
            # 保存分析结果
            analysis_result = AnalysisResult(
                stock_code=stock_code,
                strategy_name=strategy_name,
                analysis_date=datetime.now(),
                score=result['score'],
                indicators=result['indicators'],
                recommendation=result['recommendation'],
                risk_level=result['risk_level']
            )
            db_manager.save_analysis_result(analysis_result)
            
            return jsonify({
                'success': True,
                'data': result,
                'stock_code': stock_code,
                'strategy': strategy_name
            })
            
        except Exception as e:
            app_logger.error(f"分析股票失败: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/stocks/<stock_code>/analyze/all', methods=['POST'])
    def analyze_stock_all_strategies(stock_code: str):
        """使用所有策略分析股票"""
        try:
            # 获取请求参数
            data = request.get_json() or {}
            days = data.get('days', 30)
            
            # 获取股票数据
            start_date = datetime.now() - timedelta(days=days)
            stock_data = db_manager.get_stock_data(stock_code, start_date)
            
            if not stock_data:
                return jsonify({
                    'success': False,
                    'error': '未找到股票数据'
                }), 404
            
            # 使用所有策略分析
            results = strategy_manager.analyze_stock_all_strategies(stock_data)
            
            # 保存分析结果
            for strategy_name, result in results.items():
                analysis_result = AnalysisResult(
                    stock_code=stock_code,
                    strategy_name=strategy_name,
                    analysis_date=datetime.now(),
                    score=result['score'],
                    indicators=result['indicators'],
                    recommendation=result['recommendation'],
                    risk_level=result['risk_level']
                )
                db_manager.save_analysis_result(analysis_result)
            
            return jsonify({
                'success': True,
                'data': results,
                'stock_code': stock_code,
                'strategies_count': len(results)
            })
            
        except Exception as e:
            app_logger.error(f"全策略分析股票失败: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/analysis/results', methods=['GET'])
    def get_analysis_results():
        """获取分析结果"""
        try:
            # 获取查询参数
            stock_code = request.args.get('stock_code')
            strategy_name = request.args.get('strategy')
            limit = request.args.get('limit', 100, type=int)
            
            results = db_manager.get_analysis_results(stock_code, strategy_name, limit)
            
            return jsonify({
                'success': True,
                'data': results,
                'count': len(results)
            })
            
        except Exception as e:
            app_logger.error(f"获取分析结果失败: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/strategies', methods=['GET'])
    def get_strategies():
        """获取可用策略列表"""
        try:
            strategies = strategy_manager.list_strategies()
            strategy_info = []
            
            for strategy_name in strategies:
                strategy = strategy_manager.get_strategy(strategy_name)
                if strategy:
                    strategy_info.append({
                        'name': strategy.name,
                        'description': strategy.description,
                        'version': strategy.version,
                        'config': strategy.config
                    })
            
            return jsonify({
                'success': True,
                'data': strategy_info,
                'count': len(strategy_info)
            })
            
        except Exception as e:
            app_logger.error(f"获取策略列表失败: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.route('/api/data/collect', methods=['POST'])
    def collect_data():
        """手动触发数据采集"""
        try:
            data = request.get_json() or {}
            collect_type = data.get('type', 'realtime')  # realtime, history, stocks, indexes
            
            if collect_type == 'stocks':
                # 更新股票列表
                stock_list = data_collector.get_stock_list()
                if stock_list:
                    db_manager.save_stock_list(stock_list)
                    return jsonify({
                        'success': True,
                        'message': f'成功更新 {len(stock_list)} 只股票信息'
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': '获取股票列表失败'
                    }), 500
            
            elif collect_type == 'indexes':
                # 采集指数数据
                success = data_collector.collect_all_indexes()
                return jsonify({
                    'success': success,
                    'message': '指数数据采集完成' if success else '指数数据采集失败'
                })
            
            elif collect_type == 'realtime':
                # 采集实时数据
                active_stocks = db_manager.get_active_stocks()
                codes = [stock['code'] for stock in active_stocks[:100]]  # 限制数量避免API限制
                
                realtime_data = data_collector.get_realtime_stock_data(codes)
                if realtime_data:
                    db_manager.save_stock_data(realtime_data)
                    return jsonify({
                        'success': True,
                        'message': f'成功采集 {len(realtime_data)} 只股票实时数据'
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': '获取实时数据失败'
                    }), 500
            
            else:
                return jsonify({
                    'success': False,
                    'error': '不支持的采集类型'
                }), 400
                
        except Exception as e:
            app_logger.error(f"数据采集失败: {e}")
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'error': 'API接口不存在'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'success': False,
            'error': '服务器内部错误'
        }), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(
        host=Config.API_HOST,
        port=Config.API_PORT,
        debug=Config.API_DEBUG
    )
