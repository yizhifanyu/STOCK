"""
Dash Web 应用
"""
import dash
from dash import dcc, html, Input, Output, State, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import requests
from datetime import datetime, timedelta
import json

from config import Config
from utils.logger import app_logger

# 创建Dash应用
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Stock-Zen 股票分析系统"

# API基础URL
API_BASE_URL = f"http://{Config.API_HOST}:{Config.API_PORT}/api"

def create_layout():
    """创建页面布局"""
    return dbc.Container([
        # 标题栏
        dbc.Row([
            dbc.Col([
                html.H1("Stock-Zen 股票分析系统", className="text-center mb-4"),
                html.Hr()
            ])
        ]),
        
        # 控制面板
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5("股票分析", className="card-title"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Label("股票代码:"),
                                dbc.Input(
                                    id="stock-code-input",
                                    placeholder="输入股票代码，如: 000001",
                                    value="000001"
                                )
                            ], width=4),
                            dbc.Col([
                                dbc.Label("分析策略:"),
                                dcc.Dropdown(
                                    id="strategy-dropdown",
                                    options=[
                                        {"label": "趋势分析", "value": "trend_analysis"},
                                        {"label": "动量策略", "value": "momentum_strategy"},
                                        {"label": "价值成长", "value": "value_growth"},
                                        {"label": "全部策略", "value": "all"}
                                    ],
                                    value="trend_analysis"
                                )
                            ], width=4),
                            dbc.Col([
                                dbc.Label("分析天数:"),
                                dbc.Input(
                                    id="days-input",
                                    type="number",
                                    value=30,
                                    min=10,
                                    max=365
                                )
                            ], width=2),
                            dbc.Col([
                                dbc.Label(" "),
                                dbc.Button(
                                    "开始分析",
                                    id="analyze-button",
                                    color="primary",
                                    className="d-block"
                                )
                            ], width=2)
                        ])
                    ])
                ])
            ])
        ], className="mb-4"),
        
        # 分析结果展示
        dbc.Row([
            dbc.Col([
                dcc.Loading(
                    id="loading",
                    children=[html.Div(id="analysis-results")],
                    type="default"
                )
            ])
        ]),
        
        # 股票数据图表
        dbc.Row([
            dbc.Col([
                dcc.Loading(
                    id="loading-chart",
                    children=[dcc.Graph(id="stock-chart")],
                    type="default"
                )
            ])
        ], className="mt-4"),
        
        # 数据采集控制
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5("数据管理", className="card-title"),
                        dbc.Row([
                            dbc.Col([
                                dbc.Button("更新股票列表", id="update-stocks-btn", color="info", className="me-2"),
                                dbc.Button("采集实时数据", id="collect-realtime-btn", color="success", className="me-2"),
                                dbc.Button("采集指数数据", id="collect-indexes-btn", color="warning")
                            ])
                        ]),
                        html.Div(id="data-management-result", className="mt-3")
                    ])
                ])
            ])
        ], className="mt-4")
    ], fluid=True)

app.layout = create_layout()

@app.callback(
    Output("analysis-results", "children"),
    [Input("analyze-button", "n_clicks")],
    [State("stock-code-input", "value"),
     State("strategy-dropdown", "value"),
     State("days-input", "value")]
)
def analyze_stock(n_clicks, stock_code, strategy, days):
    """分析股票回调函数"""
    if not n_clicks or not stock_code:
        return html.Div("请输入股票代码并点击分析按钮")
    
    try:
        # 调用API进行分析
        if strategy == "all":
            url = f"{API_BASE_URL}/stocks/{stock_code}/analyze/all"
        else:
            url = f"{API_BASE_URL}/stocks/{stock_code}/analyze"
        
        payload = {"strategy": strategy, "days": days} if strategy != "all" else {"days": days}
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                return create_analysis_result_cards(data["data"], stock_code)
            else:
                return dbc.Alert(f"分析失败: {data.get('error', '未知错误')}", color="danger")
        else:
            return dbc.Alert(f"API请求失败: {response.status_code}", color="danger")
            
    except Exception as e:
        return dbc.Alert(f"分析过程中发生错误: {str(e)}", color="danger")

def create_analysis_result_cards(results, stock_code):
    """创建分析结果卡片"""
    if isinstance(results, dict) and "score" in results:
        # 单个策略结果
        return create_single_strategy_card(results, stock_code)
    else:
        # 多个策略结果
        cards = []
        for strategy_name, result in results.items():
            cards.append(create_single_strategy_card(result, stock_code, strategy_name))
        return html.Div(cards)

def create_single_strategy_card(result, stock_code, strategy_name=None):
    """创建单个策略结果卡片"""
    strategy_names = {
        "trend_analysis": "趋势分析",
        "momentum_strategy": "动量策略", 
        "value_growth": "价值成长"
    }
    
    display_name = strategy_names.get(strategy_name or result.get("strategy_name", ""), strategy_name or "分析结果")
    
    # 根据评分确定颜色
    score = result.get("score", 0)
    if score >= 80:
        color = "success"
    elif score >= 60:
        color = "info"
    elif score >= 40:
        color = "warning"
    else:
        color = "danger"
    
    indicators = result.get("indicators", {})
    
    return dbc.Card([
        dbc.CardHeader(html.H5(f"{display_name} - {stock_code}")),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.H3(f"{score:.1f}分", className=f"text-{color}"),
                    html.P(f"推荐: {result.get('recommendation', 'N/A')}", className="mb-1"),
                    html.P(f"风险: {result.get('risk_level', 'N/A')}", className="mb-0")
                ], width=3),
                dbc.Col([
                    html.H6("技术指标:", className="mb-2"),
                    html.Div([
                        html.P(f"{key}: {value}", className="mb-1 small")
                        for key, value in indicators.items()
                        if value is not None
                    ])
                ], width=9)
            ])
        ])
    ], className="mb-3")

@app.callback(
    Output("stock-chart", "figure"),
    [Input("analyze-button", "n_clicks")],
    [State("stock-code-input", "value"),
     State("days-input", "value")]
)
def update_stock_chart(n_clicks, stock_code, days):
    """更新股票图表"""
    if not n_clicks or not stock_code:
        return go.Figure()
    
    try:
        # 获取股票数据
        url = f"{API_BASE_URL}/stocks/{stock_code}/data"
        params = {"days": days}
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data["success"] and data["data"]:
                df = pd.DataFrame(data["data"])
                df['date'] = pd.to_datetime(df['date'])
                df = df.sort_values('date')
                
                # 创建K线图
                fig = go.Figure(data=go.Candlestick(
                    x=df['date'],
                    open=df['open_price'],
                    high=df['high_price'],
                    low=df['low_price'],
                    close=df['close_price'],
                    name=stock_code
                ))
                
                fig.update_layout(
                    title=f"{stock_code} 股价走势图",
                    xaxis_title="日期",
                    yaxis_title="价格",
                    height=500
                )
                
                return fig
        
        return go.Figure().add_annotation(
            text="无法获取股票数据",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        
    except Exception as e:
        return go.Figure().add_annotation(
            text=f"图表加载失败: {str(e)}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )

# 数据管理回调函数
@app.callback(
    Output("data-management-result", "children"),
    [Input("update-stocks-btn", "n_clicks"),
     Input("collect-realtime-btn", "n_clicks"),
     Input("collect-indexes-btn", "n_clicks")]
)
def handle_data_management(update_clicks, realtime_clicks, indexes_clicks):
    """处理数据管理操作"""
    ctx = dash.callback_context
    if not ctx.triggered:
        return ""
    
    button_id = ctx.triggered[0]["prop_id"].split(".")[0]
    
    try:
        if button_id == "update-stocks-btn":
            response = requests.post(f"{API_BASE_URL}/data/collect", 
                                   json={"type": "stocks"}, timeout=30)
        elif button_id == "collect-realtime-btn":
            response = requests.post(f"{API_BASE_URL}/data/collect", 
                                   json={"type": "realtime"}, timeout=30)
        elif button_id == "collect-indexes-btn":
            response = requests.post(f"{API_BASE_URL}/data/collect", 
                                   json={"type": "indexes"}, timeout=30)
        else:
            return ""
        
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                return dbc.Alert(data["message"], color="success", dismissable=True)
            else:
                return dbc.Alert(f"操作失败: {data.get('error', '未知错误')}", color="danger", dismissable=True)
        else:
            return dbc.Alert(f"请求失败: {response.status_code}", color="danger", dismissable=True)
            
    except Exception as e:
        return dbc.Alert(f"操作失败: {str(e)}", color="danger", dismissable=True)

if __name__ == "__main__":
    app.run_server(
        host=Config.WEB_HOST,
        port=Config.WEB_PORT,
        debug=Config.WEB_DEBUG
    )
