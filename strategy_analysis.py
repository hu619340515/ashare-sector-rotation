"""
策略分析模块
包含绩效指标计算、对比分析、风险评估
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class StrategyAnalyzer:
    def __init__(self):
        self.results = {}
        
    def calculate_detailed_metrics(self, returns_series, benchmark_returns=None):
        """计算详细绩效指标"""
        metrics = {}
        
        # 基本收益指标
        total_return = (returns_series.iloc[-1] / returns_series.iloc[0]) - 1
        annual_return = (1 + total_return) ** (252/len(returns_series)) - 1
        
        metrics['总收益率'] = total_return
        metrics['年化收益率'] = annual_return
        metrics['期末净值'] = returns_series.iloc[-1]
        
        # 风险指标
        volatility = returns_series.std() * np.sqrt(252)
        metrics['年化波动率'] = volatility
        
        # 夏普比率 (假设无风险利率3%)
        risk_free_rate = 0.03
        excess_return = annual_return - risk_free_rate
        sharpe_ratio = excess_return / volatility if volatility > 0 else 0
        metrics['夏普比率'] = sharpe_ratio
        
        # 最大回撤
        cumulative = (1 + returns_series).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        metrics['最大回撤'] = max_drawdown
        
        # 胜率
        winning_trades = (returns_series > 0).sum()
        total_trades = len(returns_series)
        win_rate = winning_trades / total_trades
        metrics['胜率'] = win_rate
        
        # 与基准对比
        if benchmark_returns is not None:
            excess_returns = returns_series - benchmark_returns
            tracking_error = excess_returns.std() * np.sqrt(252)
            information_ratio = (annual_return - (benchmark_returns.mean()*252)) / tracking_error if tracking_error > 0 else 0
            
            metrics['基准年化收益'] = benchmark_returns.mean() * 252
            metrics['超额收益'] = annual_return - (benchmark_returns.mean() * 252)
            metrics['信息比率'] = information_ratio
            
        return metrics
    
    def monthly_performance_analysis(self, returns_series):
        """月度绩效分析"""
        monthly_returns = returns_series.resample('M').apply(lambda x: (x+1).prod()-1)
        
        analysis = {
            '月度平均收益': monthly_returns.mean(),
            '月度收益标准差': monthly_returns.std(),
            '正收益月数': (monthly_returns > 0).sum(),
            '负收益月数': (monthly_returns < 0).sum(),
            '月度胜率': (monthly_returns > 0).sum() / len(monthly_returns)
        }
        
        return analysis, monthly_returns
    
    def yearly_performance_decomposition(self, returns_series):
        """年度绩效分解"""
        yearly_returns = returns_series.resample('Y').apply(lambda x: (x+1).prod()-1)
        
        decomposition = {
            '年度收益率': yearly_returns.to_dict(),
            '年度平均收益': yearly_returns.mean(),
            '最佳年份': yearly_returns.max(),
            '最差年份': yearly_returns.min()
        }
        
        return decomposition
    
    def generate_performance_report(self, strategy_results, benchmark_results=None):
        """生成综合绩效报告"""
        report = []
        report.append("="*60)
        report.append("五大板块轮动策略回测报告")
        report.append("="*60)
        report.append(f"回测期间: 2019-01-01 至 2026-04-01")
        report.append(f"初始资金: 200,000 CNY")
        report.append(f"交易成本: 单边0.1%")
        report.append("")
        
        # 核心指标对比表
        report.append("【核心绩效指标对比】")
        report.append("-"*60)
        
        comparison_data = {
            '指标': ['总收益率', '年化收益率', '年化波动率', '夏普比率', '最大回撤', '胜率'],
            '策略': [
                f"{strategy_results.get('总收益率', 0)*100:.2f}%",
                f"{strategy_results.get('年化收益率', 0)*100:.2f}%",
                f"{strategy_results.get('年化波动率', 0)*100:.2f}%",
                f"{strategy_results.get('夏普比率', 0):.3f}",
                f"{strategy_results.get('最大回撤', 0)*100:.2f}%",
                f"{strategy_results.get('胜率', 0)*100:.2f}%"
            ]
        }
        
        if benchmark_results:
            comparison_data['沪深300'] = [
                f"{benchmark_results.get('总收益率', 0)*100:.2f}%",
                f"{benchmark_results.get('年化收益率', 0)*100:.2f}%",
                f"{benchmark_results.get('年化波动率', 0)*100:.2f}%",
                f"{benchmark_results.get('夏普比率', 0):.3f}",
                f"{benchmark_results.get('最大回撤', 0)*100:.2f}%",
                f"{benchmark_results.get('胜率', 0)*100:.2f}%"
            ]
        
        df_comparison = pd.DataFrame(comparison_data)
        report.extend(df_comparison.to_string(index=False).split('\n'))
        
        return "\n".join(report)
    
    def plot_performance_charts(self, strategy_returns, benchmark_returns=None):
        """绘制绩效图表"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('五大板块轮动策略绩效分析', fontsize=16, fontweight='bold')
        
        # 资金曲线
        cumulative_strategy = (1 + strategy_returns).cumprod()
        axes[0,0].plot(cumulative_strategy.index, cumulative_strategy.values, label='策略', linewidth=2)
        
        if benchmark_returns is not None:
            cumulative_benchmark = (1 + benchmark_returns).cumprod()
            axes[0,0].plot(cumulative_benchmark.index, cumulative_benchmark.values, 
                         label='沪深300', linewidth=2, alpha=0.7)
        
        axes[0,0].set_title('资金曲线对比')
        axes[0,0].set_ylabel('净值')
        axes[0,0].legend()
        axes[0,0].grid(True, alpha=0.3)
        
        # 月度收益分布
        monthly_returns = strategy_returns.resample('M').apply(lambda x: (x+1).prod()-1)
        axes[0,1].hist(monthly_returns, bins=20, alpha=0.7, edgecolor='black')
        axes[0,1].set_title('月度收益分布')
        axes[0,1].set_xlabel('月度收益率')
        axes[0,1].set_ylabel('频次')
        axes[0,1].axvline(monthly_returns.mean(), color='red', linestyle='--', 
                        label=f'均值: {monthly_returns.mean():.3f}')
        axes[0,1].legend()
        
        # 滚动夏普比率
        rolling_sharpe = strategy_returns.rolling(63).apply(
            lambda x: (x.mean()*252 - 0.03) / (x.std()*np.sqrt(252)) if x.std() > 0 else 0
        )
        axes[1,0].plot(rolling_sharpe.index, rolling_sharpe.values)
        axes[1,0].set_title('63日滚动夏普比率')
        axes[1,0].set_ylabel('夏普比率')
        axes[1,0].grid(True, alpha=0.3)
        
        # 回撤曲线
        cumulative = (1 + strategy_returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        axes[1,1].fill_between(drawdown.index, drawdown.values*100, 0, alpha=0.3, color='red')
        axes[1,1].plot(drawdown.index, drawdown.values*100, color='red', linewidth=1)
        axes[1,1].set_title('回撤曲线')
        axes[1,1].set_ylabel('回撤(%)')
        axes[1,1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('/mnt/user-data/outputs/strategy_performance_charts.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        return '/mnt/user-data/outputs/strategy_performance_charts.png'

def simulate_strategy_performance():
    """模拟策略绩效数据 (用于演示)"""
    np.random.seed(42)
    dates = pd.date_range(start='2019-01-01', end='2026-04-01', freq='D')
    trading_days = len(dates)
    
    # 模拟策略收益 (假设年化15%，波动率20%)
    strategy_returns = np.random.normal(0.0006, 0.012, trading_days)
    strategy_returns = pd.Series(strategy_returns, index=dates)
    
    # 模拟基准收益 (假设年化8%，波动率22%)
    benchmark_returns = np.random.normal(0.0003, 0.014, trading_days)
    benchmark_returns = pd.Series(benchmark_returns, index=dates)
    
    return strategy_returns, benchmark_returns