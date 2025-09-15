"""
数据采集模块
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import random

from config import Config
from utils.logger import app_logger
from data.models import StockData, IndexData, StockList
from data.database import db_manager

class DataCollector:
    """数据采集器"""
    
    def __init__(self):
        self.max_workers = Config.CONCURRENT_WORKERS
        self.default_history_days = Config.DEFAULT_HISTORY_DAYS
    
    def _safe_api_call(self, func, *args, **kwargs):
        """安全的API调用，包含重试机制"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # 添加随机延迟避免API限制
                time.sleep(random.uniform(0.1, 0.5))
                return func(*args, **kwargs)
            except Exception as e:
                app_logger.warning(f"API调用失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                if attempt == max_retries - 1:
                    raise
                time.sleep(random.uniform(1, 3))
        return None
    
    def get_stock_list(self) -> List[StockList]:
        """获取股票列表"""
        try:
            app_logger.info("开始获取股票列表...")
            
            # 获取A股股票列表
            stock_info = self._safe_api_call(ak.stock_info_a_code_name)
            
            if stock_info is None or stock_info.empty:
                app_logger.error("获取股票列表失败")
                return []
            
            stock_list = []
            for _, row in stock_info.iterrows():
                # 过滤ST股票
                is_st = 'ST' in str(row['name']) or '*ST' in str(row['name'])
                
                stock = StockList(
                    code=str(row['code']),
                    name=str(row['name']),
                    market='A股',
                    is_active=True,
                    is_st=is_st
                )
                stock_list.append(stock)
            
            app_logger.info(f"获取股票列表完成，共 {len(stock_list)} 只股票")
            return stock_list
            
        except Exception as e:
            app_logger.error(f"获取股票列表失败: {e}")
            return []
    
    def get_stock_history_data(self, code: str, start_date: Optional[str] = None, 
                              end_date: Optional[str] = None) -> List[StockData]:
        """获取股票历史数据"""
        try:
            if not start_date:
                start_date = (datetime.now() - timedelta(days=self.default_history_days)).strftime('%Y%m%d')
            if not end_date:
                end_date = datetime.now().strftime('%Y%m%d')
            
            # 获取股票历史数据
            df = self._safe_api_call(ak.stock_zh_a_hist, symbol=code, period="daily", 
                                   start_date=start_date, end_date=end_date, adjust="")
            
            if df is None or df.empty:
                return []
            
            stock_data_list = []
            for _, row in df.iterrows():
                try:
                    stock_data = StockData(
                        code=code,
                        name="",  # 需要从股票列表中获取
                        date=pd.to_datetime(row['日期']),
                        open_price=float(row['开盘']),
                        close_price=float(row['收盘']),
                        high_price=float(row['最高']),
                        low_price=float(row['最低']),
                        volume=int(row['成交量']),
                        amount=float(row['成交额']),
                        turnover_rate=float(row.get('换手率', 0)) if pd.notna(row.get('换手率')) else None
                    )
                    stock_data_list.append(stock_data)
                except Exception as e:
                    app_logger.warning(f"处理股票 {code} 数据行失败: {e}")
                    continue
            
            return stock_data_list
            
        except Exception as e:
            app_logger.error(f"获取股票 {code} 历史数据失败: {e}")
            return []
    
    def get_realtime_stock_data(self, codes: List[str]) -> List[StockData]:
        """获取实时股票数据"""
        try:
            app_logger.info(f"开始获取 {len(codes)} 只股票的实时数据...")
            
            # 获取实时行情数据
            df = self._safe_api_call(ak.stock_zh_a_spot_em)
            
            if df is None or df.empty:
                app_logger.error("获取实时股票数据失败")
                return []
            
            # 过滤指定股票代码
            if codes:
                df = df[df['代码'].isin(codes)]
            
            stock_data_list = []
            current_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            
            for _, row in df.iterrows():
                try:
                    stock_data = StockData(
                        code=str(row['代码']),
                        name=str(row['名称']),
                        date=current_date,
                        open_price=float(row['今开']),
                        close_price=float(row['最新价']),
                        high_price=float(row['最高']),
                        low_price=float(row['最低']),
                        volume=int(row['成交量']),
                        amount=float(row['成交额']),
                        turnover_rate=float(row.get('换手率', 0)) if pd.notna(row.get('换手率')) else None,
                        pe_ratio=float(row.get('市盈率-动态', 0)) if pd.notna(row.get('市盈率-动态')) else None,
                        market_cap=float(row.get('总市值', 0)) if pd.notna(row.get('总市值')) else None
                    )
                    stock_data_list.append(stock_data)
                except Exception as e:
                    app_logger.warning(f"处理实时数据行失败: {e}")
                    continue
            
            app_logger.info(f"获取实时股票数据完成，共 {len(stock_data_list)} 只股票")
            return stock_data_list
            
        except Exception as e:
            app_logger.error(f"获取实时股票数据失败: {e}")
            return []
    
    def get_index_data(self, index_code: str, start_date: Optional[str] = None, 
                      end_date: Optional[str] = None) -> List[IndexData]:
        """获取指数数据"""
        try:
            if not start_date:
                start_date = (datetime.now() - timedelta(days=self.default_history_days)).strftime('%Y%m%d')
            if not end_date:
                end_date = datetime.now().strftime('%Y%m%d')
            
            # 获取指数历史数据
            df = self._safe_api_call(ak.stock_zh_index_daily, symbol=index_code)
            
            if df is None or df.empty:
                return []
            
            # 过滤日期范围
            df['date'] = pd.to_datetime(df['date'])
            start_dt = pd.to_datetime(start_date)
            end_dt = pd.to_datetime(end_date)
            df = df[(df['date'] >= start_dt) & (df['date'] <= end_dt)]
            
            index_data_list = []
            for _, row in df.iterrows():
                try:
                    index_data = IndexData(
                        code=index_code,
                        name=self._get_index_name(index_code),
                        date=row['date'],
                        open_price=float(row['open']),
                        close_price=float(row['close']),
                        high_price=float(row['high']),
                        low_price=float(row['low']),
                        volume=int(row.get('volume', 0)) if pd.notna(row.get('volume')) else None,
                        amount=float(row.get('amount', 0)) if pd.notna(row.get('amount')) else None
                    )
                    index_data_list.append(index_data)
                except Exception as e:
                    app_logger.warning(f"处理指数 {index_code} 数据行失败: {e}")
                    continue
            
            return index_data_list
            
        except Exception as e:
            app_logger.error(f"获取指数 {index_code} 数据失败: {e}")
            return []
    
    def _get_index_name(self, index_code: str) -> str:
        """获取指数名称"""
        index_names = {
            'sh000001': '上证指数',
            'sz399001': '深证成指',
            'sz399006': '创业板指',
            'sz399300': '沪深300',
            'sz399905': '中证500'
        }
        return index_names.get(index_code, index_code)
    
    def collect_batch_stock_data(self, codes: List[str], start_date: Optional[str] = None, 
                                end_date: Optional[str] = None) -> bool:
        """批量采集股票数据"""
        try:
            app_logger.info(f"开始批量采集 {len(codes)} 只股票的历史数据...")
            
            def collect_single_stock(code):
                try:
                    data = self.get_stock_history_data(code, start_date, end_date)
                    if data:
                        db_manager.save_stock_data(data)
                        return len(data)
                    return 0
                except Exception as e:
                    app_logger.error(f"采集股票 {code} 数据失败: {e}")
                    return 0
            
            total_records = 0
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                future_to_code = {executor.submit(collect_single_stock, code): code for code in codes}
                
                for future in as_completed(future_to_code):
                    code = future_to_code[future]
                    try:
                        records = future.result()
                        total_records += records
                        app_logger.info(f"股票 {code} 采集完成，获得 {records} 条记录")
                    except Exception as e:
                        app_logger.error(f"股票 {code} 采集失败: {e}")
            
            app_logger.info(f"批量采集完成，总共获得 {total_records} 条记录")
            return True
            
        except Exception as e:
            app_logger.error(f"批量采集股票数据失败: {e}")
            return False
    
    def collect_all_indexes(self) -> bool:
        """采集所有主要指数数据"""
        try:
            indexes = ['sh000001', 'sz399001', 'sz399006', 'sz399300', 'sz399905']
            
            for index_code in indexes:
                app_logger.info(f"开始采集指数 {index_code} 数据...")
                index_data = self.get_index_data(index_code)
                if index_data:
                    db_manager.save_index_data(index_data)
                    app_logger.info(f"指数 {index_code} 采集完成，获得 {len(index_data)} 条记录")
                else:
                    app_logger.warning(f"指数 {index_code} 未获取到数据")
            
            return True
            
        except Exception as e:
            app_logger.error(f"采集指数数据失败: {e}")
            return False

# 创建全局数据采集器实例
data_collector = DataCollector()
