"""
数据库操作模块
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import pymongo
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.collection import Collection
from pymongo.database import Database

from config import Config
from utils.logger import app_logger
from data.models import StockData, IndexData, AnalysisResult, StockList

class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self):
        self.client: Optional[MongoClient] = None
        self.db: Optional[Database] = None
        self.connect()
    
    def connect(self):
        """连接数据库"""
        try:
            self.client = MongoClient(Config.MONGODB_URI)
            self.db = self.client[Config.MONGODB_DB]
            # 测试连接
            self.client.admin.command('ping')
            app_logger.info(f"成功连接到MongoDB: {Config.MONGODB_URI}")
            self._create_indexes()
        except Exception as e:
            app_logger.error(f"连接MongoDB失败: {e}")
            raise
    
    def _create_indexes(self):
        """创建索引"""
        try:
            # 股票数据索引
            self.db.stock_data.create_index([("code", ASCENDING), ("date", DESCENDING)])
            self.db.stock_data.create_index([("date", DESCENDING)])
            
            # 指数数据索引
            self.db.index_data.create_index([("code", ASCENDING), ("date", DESCENDING)])
            
            # 分析结果索引
            self.db.analysis_results.create_index([("stock_code", ASCENDING), ("analysis_date", DESCENDING)])
            self.db.analysis_results.create_index([("strategy_name", ASCENDING)])
            
            # 股票列表索引
            self.db.stock_list.create_index([("code", ASCENDING)], unique=True)
            
            app_logger.info("数据库索引创建完成")
        except Exception as e:
            app_logger.error(f"创建索引失败: {e}")
    
    def close(self):
        """关闭数据库连接"""
        if self.client:
            self.client.close()
            app_logger.info("数据库连接已关闭")
    
    # 股票数据操作
    def save_stock_data(self, stock_data: List[StockData]) -> bool:
        """保存股票数据"""
        try:
            if not stock_data:
                return True
            
            collection = self.db.stock_data
            operations = []
            
            for data in stock_data:
                filter_query = {"code": data.code, "date": data.date}
                update_data = data.dict(exclude={"id"})
                update_data["updated_at"] = datetime.now()
                
                operations.append(
                    pymongo.UpdateOne(
                        filter_query,
                        {"$set": update_data},
                        upsert=True
                    )
                )
            
            if operations:
                result = collection.bulk_write(operations)
                app_logger.info(f"保存股票数据: {result.upserted_count} 新增, {result.modified_count} 更新")
            
            return True
        except Exception as e:
            app_logger.error(f"保存股票数据失败: {e}")
            return False
    
    def get_stock_data(self, code: str, start_date: Optional[datetime] = None, 
                      end_date: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """获取股票数据"""
        try:
            collection = self.db.stock_data
            query = {"code": code}
            
            if start_date or end_date:
                date_query = {}
                if start_date:
                    date_query["$gte"] = start_date
                if end_date:
                    date_query["$lte"] = end_date
                query["date"] = date_query
            
            cursor = collection.find(query).sort("date", DESCENDING)
            return list(cursor)
        except Exception as e:
            app_logger.error(f"获取股票数据失败: {e}")
            return []
    
    def get_latest_stock_data(self, code: str) -> Optional[Dict[str, Any]]:
        """获取最新股票数据"""
        try:
            collection = self.db.stock_data
            result = collection.find_one({"code": code}, sort=[("date", DESCENDING)])
            return result
        except Exception as e:
            app_logger.error(f"获取最新股票数据失败: {e}")
            return None
    
    # 指数数据操作
    def save_index_data(self, index_data: List[IndexData]) -> bool:
        """保存指数数据"""
        try:
            if not index_data:
                return True
            
            collection = self.db.index_data
            operations = []
            
            for data in index_data:
                filter_query = {"code": data.code, "date": data.date}
                update_data = data.dict(exclude={"id"})
                update_data["updated_at"] = datetime.now()
                
                operations.append(
                    pymongo.UpdateOne(
                        filter_query,
                        {"$set": update_data},
                        upsert=True
                    )
                )
            
            if operations:
                result = collection.bulk_write(operations)
                app_logger.info(f"保存指数数据: {result.upserted_count} 新增, {result.modified_count} 更新")
            
            return True
        except Exception as e:
            app_logger.error(f"保存指数数据失败: {e}")
            return False
    
    # 分析结果操作
    def save_analysis_result(self, result: AnalysisResult) -> bool:
        """保存分析结果"""
        try:
            collection = self.db.analysis_results
            result_dict = result.dict(exclude={"id"})
            collection.insert_one(result_dict)
            app_logger.info(f"保存分析结果: {result.stock_code} - {result.strategy_name}")
            return True
        except Exception as e:
            app_logger.error(f"保存分析结果失败: {e}")
            return False
    
    def get_analysis_results(self, stock_code: Optional[str] = None, 
                           strategy_name: Optional[str] = None,
                           limit: int = 100) -> List[Dict[str, Any]]:
        """获取分析结果"""
        try:
            collection = self.db.analysis_results
            query = {}
            
            if stock_code:
                query["stock_code"] = stock_code
            if strategy_name:
                query["strategy_name"] = strategy_name
            
            cursor = collection.find(query).sort("analysis_date", DESCENDING).limit(limit)
            return list(cursor)
        except Exception as e:
            app_logger.error(f"获取分析结果失败: {e}")
            return []
    
    # 股票列表操作
    def save_stock_list(self, stock_list: List[StockList]) -> bool:
        """保存股票列表"""
        try:
            if not stock_list:
                return True
            
            collection = self.db.stock_list
            operations = []
            
            for stock in stock_list:
                filter_query = {"code": stock.code}
                update_data = stock.dict(exclude={"id"})
                update_data["updated_at"] = datetime.now()
                
                operations.append(
                    pymongo.UpdateOne(
                        filter_query,
                        {"$set": update_data},
                        upsert=True
                    )
                )
            
            if operations:
                result = collection.bulk_write(operations)
                app_logger.info(f"保存股票列表: {result.upserted_count} 新增, {result.modified_count} 更新")
            
            return True
        except Exception as e:
            app_logger.error(f"保存股票列表失败: {e}")
            return False
    
    def get_active_stocks(self) -> List[Dict[str, Any]]:
        """获取活跃股票列表"""
        try:
            collection = self.db.stock_list
            cursor = collection.find({"is_active": True, "is_st": False})
            return list(cursor)
        except Exception as e:
            app_logger.error(f"获取活跃股票列表失败: {e}")
            return []

# 创建全局数据库管理器实例
db_manager = DatabaseManager()
