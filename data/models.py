"""
数据模型定义
"""
from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from bson import ObjectId

class PyObjectId(ObjectId):
    """自定义ObjectId类型"""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")
        return field_schema

class StockData(BaseModel):
    """股票数据模型"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    code: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    date: datetime = Field(..., description="交易日期")
    open_price: float = Field(..., description="开盘价")
    close_price: float = Field(..., description="收盘价")
    high_price: float = Field(..., description="最高价")
    low_price: float = Field(..., description="最低价")
    volume: int = Field(..., description="成交量")
    amount: float = Field(..., description="成交额")
    turnover_rate: Optional[float] = Field(None, description="换手率")
    pe_ratio: Optional[float] = Field(None, description="市盈率")
    market_cap: Optional[float] = Field(None, description="总市值")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class IndexData(BaseModel):
    """指数数据模型"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    code: str = Field(..., description="指数代码")
    name: str = Field(..., description="指数名称")
    date: datetime = Field(..., description="交易日期")
    open_price: float = Field(..., description="开盘价")
    close_price: float = Field(..., description="收盘价")
    high_price: float = Field(..., description="最高价")
    low_price: float = Field(..., description="最低价")
    volume: Optional[int] = Field(None, description="成交量")
    amount: Optional[float] = Field(None, description="成交额")
    change_rate: Optional[float] = Field(None, description="涨跌幅")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class AnalysisResult(BaseModel):
    """分析结果模型"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    stock_code: str = Field(..., description="股票代码")
    strategy_name: str = Field(..., description="策略名称")
    analysis_date: datetime = Field(..., description="分析日期")
    score: float = Field(..., description="分析评分")
    indicators: Dict[str, Any] = Field(..., description="技术指标")
    recommendation: str = Field(..., description="投资建议")
    risk_level: str = Field(..., description="风险等级")
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class StockList(BaseModel):
    """股票列表模型"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    code: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    market: str = Field(..., description="市场类型")
    industry: Optional[str] = Field(None, description="所属行业")
    is_active: bool = Field(True, description="是否活跃")
    is_st: bool = Field(False, description="是否ST股票")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
