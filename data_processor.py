"""
数据处理模块 - 五大板块轮动策略
包含FloMo指标计算、板块数据获取、成分股定义
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class DataProcessor:
    def __init__(self):
        self.sectors = {
            '养殖': ['002714.SZ', '002157.SZ', '300498.SZ', '002385.SZ', '000876.SZ'],  # 牧原、正邦、温氏、大北农、新希望
            '房地产': ['000002.SZ', '600048.SH', '001979.SZ', '600606.SH', '000656.SZ'],  # 万科、保利、招商、绿地、金科
            '科技': ['000977.SZ', '002415.SZ', '300454.SZ', '603019.SH', '688111.SH'],  # 浪潮、海康、深信服、中科曙光、金山办公
            '医疗': ['600276.SH', '000538.SZ', '300760.SZ', '002821.SZ', '300015.SZ'],  # 恒瑞、云南白药、迈瑞、凯莱英、爱尔眼科
            '新能源': ['300750.SZ', '002594.SZ', '300014.SZ', '002460.SZ', '300274.SZ']   # 宁德时代、比亚迪、亿纬锂能、赣锋锂业、阳光电源
        }
        
        self.sector_names = list(self.sectors.keys())
        
    def calculate_flomo(self, prices, volumes, period=20):
        """
        计算资金流动量指标 FloMo
        基于改进的CMF(蔡金资金流量)指标
        """
        # 计算典型价格
        typical_price = (prices['high'] + prices['low'] + prices['close']) / 3
        
        # 计算资金流量乘数
        money_flow_multiplier = ((typical_price - prices['low']) - (prices['high'] - typical_price)) / (prices['high'] - prices['low'])
        money_flow_multiplier = money_flow_multiplier.fillna(0)
        
        # 计算资金流量
        money_flow_volume = money_flow_multiplier * volumes['volume']
        
        # 计算FloMo (20日资金流量移动平均)
        flomo = money_flow_volume.rolling(window=period).mean()
        
        return flomo
    
    def get_sector_data(self, start_date, end_date):
        """
        获取板块数据并计算FloMo指标
        模拟真实数据获取过程
        """
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        sector_data = {}
        
        # 模拟各板块的价格和资金流数据
        np.random.seed(42)  # 固定随机种子确保可重现
        
        for sector, stocks in self.sectors.items():
            n_days = len(dates)
            
            # 模拟股价走势 (基于不同板块特性)
            if sector == '养殖':
                base_return = 0.0002  # 猪周期波动较大
                volatility = 0.03
            elif sector == '房地产':
                base_return = 0.0001  # 政策敏感
                volatility = 0.025
            elif sector == '科技':
                base_return = 0.0003  # AI基建增长潜力
                volatility = 0.035
            elif sector == '医疗':
                base_return = 0.00025  # 稳健增长
                volatility = 0.028
            else:  # 新能源
                base_return = 0.00035  # 储能高成长
                volatility = 0.04
                
            # 生成价格序列
            returns = np.random.normal(base_return, volatility, n_days)
            prices = 100 * np.exp(np.cumsum(returns))
            
            # 生成OHLC数据
            sector_data[sector] = pd.DataFrame({
                'date': dates,
                'open': prices * (1 + np.random.normal(0, 0.005, n_days)),
                'high': prices * (1 + np.abs(np.random.normal(0, 0.01, n_days))),
                'low': prices * (1 - np.abs(np.random.normal(0, 0.01, n_days))),
                'close': prices,
                'volume': np.random.lognormal(15, 0.5, n_days)
            })
            
            sector_data[sector].set_index('date', inplace=True)
        
        return sector_data
    
    def get_benchmark_data(self, start_date, end_date):
        """
        获取沪深300基准数据
        """
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        np.random.seed(123)
        
        # 模拟沪深300走势
        n_days = len(dates)
        returns = np.random.normal(0.00015, 0.02, n_days)
        prices = 3000 * np.exp(np.cumsum(returns))
        
        benchmark = pd.DataFrame({
            'date': dates,
            'open': prices * (1 + np.random.normal(0, 0.003, n_days)),
            'high': prices * (1 + np.abs(np.random.normal(0, 0.008, n_days))),
            'low': prices * (1 - np.abs(np.random.normal(0, 0.008, n_days))),
            'close': prices,
            'volume': np.random.lognormal(16, 0.3, n_days)
        })
        
        benchmark.set_index('date', inplace=True)
        return benchmark