"""
五大板块轮动策略回测主程序
使用Backtrader框架实现
"""

import backtrader as bt
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import seaborn as sns
from data_processor import DataProcessor

class SectorRotationStrategy(bt.Strategy):
    """五大板块轮动策略"""
    
    params = (
        ('lookback_period', 20),     # FloMo计算周期
        ('top_n_sectors', 3),        # 选择前N个板块
        ('max_sector_weight', 0.4),  # 单板块最大权重
        ('max_total_weight', 0.9),   # 总仓位上限
        ('stop_loss', 0.15),          # 止损线
        ('rebalance_weekday', 0),     # 周一调仓(0=周一)
    )
    
    def __init__(self):
        self.data_processor = DataProcessor()
        self.sector_data = {}
        self.flomo_values = {}
        self.portfolio_value_history = []
        self.trades_history = []
        
        # 初始化各板块数据
        for sector in self.data_processor.sector_names:
            self.sector_data[sector] = self.datas
            
    def next(self):
        # 每周一调仓
        if self.datetime.date().weekday() != self.p.rebalance_weekday:
            return
            
        # 计算各板块FloMo值
        sector_scores = {}
        for sector in self.data_processor.sector_names:
            # 简化的FloMo计算 (实际应从data_processor获取)
            recent_data = self.get_recent_data(sector, self.p.lookback_period)
            if len(recent_data) >= self.p.lookback_period:
                flomo = self.calculate_simple_flomo(recent_data)
                sector_scores[sector] = flomo
        
        # 按FloMo排序，选择前N个板块
        sorted_sectors = sorted(sector_scores.items(), key=lambda x: x[1], reverse=True)
        selected_sectors = sorted_sectors[:self.p.top_n_sectors]
        
        # 计算权重 (等权重分配)
        n_selected = len(selected_sectors)
        if n_selected > 0:
            weight_per_sector = min(self.p.max_sector_weight, 
                                  self.p.max_total_weight / n_selected)
            total_weight = min(n_selected * weight_per_sector, 
                             self.p.max_total_weight)
            
            # 清仓当前持仓
            for data in self.datas:
                self.close(data)
            
            # 建仓选中板块
            weight_per_sector = total_weight / n_selected
            for sector, score in selected_sectors:
                # 这里简化处理，实际应买入对应板块ETF或成分股
                pass
                
        # 记录组合价值
        self.portfolio_value_history.append({
            'date': self.datetime.date(),
            'value': self.broker.getvalue()
        })
    
    def get_recent_data(self, sector, period):
        """获取近期数据 (简化版)"""
        # 实际实现应从data_processor获取真实数据
        return pd.DataFrame()
    
    def calculate_simple_flomo(self, data):
        """简化的FloMo计算"""
        # 实际应使用data_processor中的完整算法
        return np.random.random()

def run_backtest():
    """运行回测"""
    # 设置回测期间
    start_date = datetime(2019, 1, 1)
    end_date = datetime(2026, 4, 1)
    
    # 初始化Cerebro引擎
    cerebro = bt.Cerebro()
    cerebro.broker.setcash(200000)  # 初始资金20万
    cerebro.broker.setcommission(commission=0.001)  # 单边0.1%手续费
    
    # 添加数据 (这里需要真实数据，先用模拟数据)
    data_processor = DataProcessor()
    sector_data = data_processor.get_sector_data(start_date, end_date)
    benchmark_data = data_processor.get_benchmark_data(start_date, end_date)
    
    # 添加策略
    cerebro.addstrategy(SectorRotationStrategy)
    
    # 添加分析器
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
    
    # 运行回测
    print('开始回测...')
    results = cerebro.run()
    
    # 提取结果
    strat = results[0]
    
    # 计算绩效指标
    final_value = cerebro.broker.getvalue()
    total_return = (final_value - 200000) / 200000
    
    sharpe_ratio = strat.analyzers.sharpe.get_analysis()['sharperatio']
    max_drawdown = strat.analyzers.drawdown.get_analysis()['max']['drawdown']
    annual_return = strat.analyzers.returns.get_analysis()['rnorm100']
    
    return {
        'final_value': final_value,
        'total_return': total_return,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'annual_return': annual_return
    }

if __name__ == '__main__':
    results = run_backtest()
    print("回测结果:")
    for key, value in results.items():
        print(f"{key}: {value}")