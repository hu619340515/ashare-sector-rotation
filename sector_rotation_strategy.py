# 基于百度股市通API的五大板块轮动策略
# 养殖、房地产、科技、医疗、新能源轮动策略

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import json

class SectorRotationStrategy:
    def __init__(self):
        # 板块配置
        self.sectors = {
            '养殖': {'code': 'HY001', 'special_factors': ['猪周期', '饲料成本'], 'max_weight': 0.4},
            '房地产': {'code': 'HY002', 'special_factors': ['政策导向', '土地成交'], 'max_weight': 0.4},
            '科技': {'code': 'HY003', 'special_factors': ['AI基础设施', '半导体'], 'max_weight': 0.4},
            '医疗': {'code': 'HY004', 'special_factors': ['创新药', '医疗器械'], 'max_weight': 0.4},
            '新能源': {'code': 'HY005', 'special_factors': ['储能', '光伏技术'], 'max_weight': 0.4}
        }
        
        # 策略参数
        self.lookback_period = 20  # 20日资金流动量计算
        self.rebalance_frequency = 'weekly'  # 周度调仓
        self.max_sector_weight = 0.4  # 单板块最大仓位40%
        self.total_max_weight = 0.9  # 总仓位不超过90%
        self.top_n_sectors = 2  # 选择前2-3个板块，默认2个
        
        # API配置
        self.baidu_api_url = "https://finance.pae.baidu.com/sapi/v1/ranks"
        self.api_params = {
            'tn': 'day',
            'type': 'industry',  # 行业板块
            'orderBy': 'floMo',   # 按资金流动排序
            'order': 'desc',      # 降序排列
            'size': 50           # 获取前50个板块
        }
    
    def fetch_sector_flow_data(self, sector_codes):
        """
        从百度股市通API获取板块资金流向数据
        参考: https://finance.pae.baidu.com/sapi/v1/ranks
        """
        try:
            params = self.api_params.copy()
            params['codes'] = ','.join(sector_codes)
            
            response = requests.get(self.baidu_api_url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return self.parse_baidu_data(data)
            else:
                print(f"API请求失败，状态码: {response.status_code}")
                return None
        except Exception as e:
            print(f"获取数据异常: {e}")
            return None
    
    def parse_baidu_data(self, raw_data):
        """解析百度股市通API返回的数据"""
        parsed_data = {}
        
        # 假设API返回格式包含板块代码、资金流动量等信息
        for item in raw_data.get('data', []):
            sector_code = item.get('code')
            flo_mo_20d = item.get('floMo', 0)  # 20日资金流动量
            flo_mo_5d = item.get('floMo5', 0)   # 5日资金流动量
            change_pct = item.get('changePct', 0)  # 涨跌幅
            
            parsed_data[sector_code] = {
                'floMo_20d': flo_mo_20d,
                'floMo_5d': flo_mo_5d,
                'change_pct': change_pct,
                'volume': item.get('volume', 0),
                'timestamp': item.get('timestamp')
            }
        
        return parsed_data
    
    def calculate_flow_strength(self, sector_data):
        """
        计算资金流入强度
        基于EPFR策略改进[citation:Sector Rotation Strategies & ETF Insights | EPFR](https://epfr.com/insights/quants-corner/sector-rotation-bottom-up/)
        """
        strength_metrics = {}
        
        for sector_name, config in self.sectors.items():
            sector_code = config['code']
            data = sector_data.get(sector_code, {})
            
            if not data:
                continue
                
            # 20日资金流动量标准化
            flo_mo_20d = data.get('floMo_20d', 0)
            flo_mo_5d = data.get('floMo_5d', 0)
            
            # 计算资金流入强度指标
            # 公式: Flow Strength = (FloMo_20d * 0.7 + FloMo_5d * 0.3) / Volatility_Adjustment
            base_strength = flo_mo_20d * 0.7 + flo_mo_5d * 0.3
            
            # 波动率调整因子 (简化版)
            volatility_factor = max(0.5, 1 - abs(data.get('change_pct', 0)) / 100)
            
            flow_strength = base_strength * volatility_factor
            
            # 特殊因素调整
            special_adjustment = self.apply_special_factor_adjustment(sector_name, data)
            flow_strength *= special_adjustment
            
            strength_metrics[sector_name] = {
                'strength': flow_strength,
                'raw_flo_mo': flo_mo_20d,
                'recent_flo_mo': flo_mo_5d,
                'volatility_factor': volatility_factor,
                'special_adjustment': special_adjustment
            }
        
        return strength_metrics
    
    def apply_special_factor_adjustment(self, sector_name, data):
        """应用板块特殊因素调整"""
        adjustment = 1.0
        
        if sector_name == '养殖':
            # 养殖板块：关注猪周期和饲料成本
            # 这里可以接入猪价指数、饲料价格指数
            # 简化版：基于季节性调整
            month = datetime.now().month
            if month in [11, 12, 1]:  # 冬季消费旺季
                adjustment = 1.2
            elif month in [6, 7, 8]:  # 夏季淡季
                adjustment = 0.8
                
        elif sector_name == '房地产':
            # 房地产：关注政策导向
            # 这里可以接入政策新闻情感分析
            policy_sentiment = 0.8  # 假设中性偏紧
            adjustment = 0.8 + policy_sentiment * 0.4
            
        elif sector_name == '科技':
            # 科技：关注AI基础设施和半导体景气度
            # 简化版：基于市场情绪
            tech_sentiment = 1.1  # 假设科技向好
            adjustment = tech_sentiment
            
        elif sector_name == '医疗':
            # 医疗：关注创新药和医疗器械
            # 老龄化趋势支撑
            demographic_factor = 1.05
            adjustment = demographic_factor
            
        elif sector_name == '新能源':
            # 新能源：关注储能和光伏技术迭代
            # 技术进步驱动
            tech_progress = 1.15
            adjustment = tech_progress
            
        return adjustment
    
    def select_target_sectors(self, strength_metrics):
        """选择目标板块"""
        # 按资金流入强度排序
        sorted_sectors = sorted(strength_metrics.items(), 
                             key=lambda x: x[1]['strength'], reverse=True)
        
        # 选择前N个板块
        selected_sectors = sorted_sectors[:self.top_n_sectors]
        
        # 动态调整选择数量：如果第3名与第2名差距不大，可考虑选3个
        if len(sorted_sectors) >= 3:
            second_strength = sorted_sectors[1][1]['strength']
            third_strength = sorted_sectors[2][1]['strength']
            if third_strength > second_strength * 0.8:  # 差距小于20%
                selected_sectors = sorted_sectors[:3]
        
        return dict(selected_sectors)
    
    def calculate_position_weights(self, selected_sectors):
        """计算仓位权重"""
        total_strength = sum([info['strength'] for info in selected_sectors.values()])
        
        if total_strength <= 0:
            # 如果总强度为负，平均分配
            num_sectors = len(selected_sectors)
            equal_weight = min(self.max_sector_weight, self.total_max_weight / num_sectors)
            weights = {sector: equal_weight for sector in selected_sectors.keys()}
        else:
            # 按强度比例分配，但不超过单板块上限
            weights = {}
            remaining_weight = self.total_max_weight
            
            # 先按比例分配
            for sector, info in selected_sectors.items():
                weight = min(info['strength'] / total_strength * self.total_max_weight, 
                           self.max_sector_weight)
                weights[sector] = weight
                remaining_weight -= weight
            
            # 如果有剩余权重且未达到上限，可适当调整
            if remaining_weight > 0.05:  # 剩余超过5%时调整
                # 简单平均分配给未达上限的板块
                adjustable_sectors = [s for s, w in weights.items() if w < self.max_sector_weight]
                if adjustable_sectors:
                    extra_per_sector = remaining_weight / len(adjustable_sectors)
                    for sector in adjustable_sectors:
                        weights[sector] = min(weights[sector] + extra_per_sector, self.max_sector_weight)
        
        return weights
    
    def risk_control_check(self, portfolio_weights, current_positions=None):
        """风险控制检查"""
        risks = []
        
        # 检查单板块仓位
        for sector, weight in portfolio_weights.items():
            if weight > self.max_sector_weight:
                risks.append(f"{sector}仓位{weight:.1%}超过上限{self.max_sector_weight:.1%}")
        
        # 检查总仓位
        total_weight = sum(portfolio_weights.values())
        if total_weight > self.total_max_weight:
            risks.append(f"总仓位{total_weight:.1%}超过上限{self.total_max_weight:.1%}")
        
        # 检查集中度风险
        if len(portfolio_weights) == 1 and list(portfolio_weights.values())[0] > 0.6:
            risks.append("单一板块过度集中")
        
        return risks
    
    def execute_rebalancing(self, target_weights, current_portfolio):
        """执行调仓"""
        trades = []
        
        # 计算需要买入/卖出的标的
        for sector in self.sectors.keys():
            target_weight = target_weights.get(sector, 0)
            current_weight = current_portfolio.get(sector, 0)
            
            weight_diff = target_weight - current_weight
            
            if abs(weight_diff) > 0.01:  # 变化超过1%才调仓
                action = "买入" if weight_diff > 0 else "卖出"
                trades.append({
                    'sector': sector,
                    'action': action,
                    'target_weight': target_weight,
                    'current_weight': current_weight,
                    'weight_change': weight_diff
                })
        
        return trades
    
    def backtest_strategy(self, start_date, end_date, initial_capital=1000000):
        """策略回测框架"""
        # 简化的回测逻辑
        dates = pd.date_range(start_date, end_date, freq='W-FRI')  # 周五调仓
        portfolio_value = [initial_capital]
        
        for date in dates[1:]:
            # 模拟获取历史数据
            sector_data = self.simulate_historical_data(date)
            
            if sector_data:
                # 计算资金流入强度
                strength_metrics = self.calculate_flow_strength(sector_data)
                
                # 选择目标板块
                selected_sectors = self.select_target_sectors(strength_metrics)
                
                # 计算权重
                weights = self.calculate_position_weights(selected_sectors)
                
                # 模拟收益 (这里需要实际的收益率数据)
                daily_return = self.simulate_daily_return(weights, date)
                
                new_value = portfolio_value[-1] * (1 + daily_return)
                portfolio_value.append(new_value)
        
        return {
            'dates': dates,
            'portfolio_values': portfolio_value,
            'returns': np.diff(portfolio_value) / portfolio_value[:-1]
        }
    
    def simulate_historical_data(self, date):
        """模拟历史数据 (实际使用时需要真实数据)"""
        # 这里返回模拟数据，实际应接入历史数据库
        np.random.seed(hash(str(date)) % (2**32))
        
        simulated_data = {}
        for sector_name, config in self.sectors.items():
            # 模拟20日资金流动量 (-10亿到+10亿)
            flo_mo_20d = np.random.normal(0, 5) * 100000000
            flo_mo_5d = np.random.normal(0, 3) * 100000000
            change_pct = np.random.normal(0, 5)
            
            simulated_data[config['code']] = {
                'floMo_20d': flo_mo_20d,
                'floMo_5d': flo_mo_5d,
                'change_pct': change_pct,
                'volume': np.random.randint(1000000, 10000000)
            }
        
        return simulated_data
    
    def simulate_daily_return(self, weights, date):
        """模拟日收益率 (实际应使用真实收益率)"""
        # 简化的收益率模拟
        base_return = 0.001  # 基准收益
        weighted_return = sum(weights.values()) * base_return
        
        # 添加随机波动
        np.random.seed(hash(str(date)) % (2**32))
        random_component = np.random.normal(0, 0.02)
        
        return weighted_return + random_component
    
    def generate_trading_signals(self):
        """生成交易信号"""
        # 获取当前板块数据
        sector_codes = [config['code'] for config in self.sectors.values()]
        sector_data = self.fetch_sector_flow_data(sector_codes)
        
        if not sector_data:
            return {"error": "无法获取板块数据"}
        
        # 计算资金流入强度
        strength_metrics = self.calculate_flow_strength(sector_data)
        
        # 选择目标板块
        selected_sectors = self.select_target_sectors(strength_metrics)
        
        # 计算仓位权重
        target_weights = self.calculate_position_weights(selected_sectors)
        
        # 风险控制检查
        risks = self.risk_control_check(target_weights)
        
        # 生成交易信号
        signals = {
            "timestamp": datetime.now().isoformat(),
            "selected_sectors": selected_sectors,
            "target_weights": target_weights,
            "risk_alerts": risks,
            "recommendation": self.generate_investment_recommendation(target_weights, risks)
        }
        
        return signals
    
    def generate_investment_recommendation(self, weights, risks):
        """生成投资建议"""
        if risks:
            risk_warning = f"注意风险: {'; '.join(risks)}"
        else:
            risk_warning = "风险可控"
        
        top_sector = max(weights.items(), key=lambda x: x[1]) if weights else ("无", 0)
        
        recommendation = f"""
        投资建议:
        - 推荐配置: {', '.join([f'{k}({v:.1%})' for k, v in weights.items()])}
        - 重点配置: {top_sector[0]} ({top_sector[1]:.1%})
        - 风险控制: {risk_warning}
        - 调仓频率: 每周评估，必要时调仓
        """
        return recommendation

# 使用示例
if __name__ == "__main__":
    strategy = SectorRotationStrategy()
    
    # 生成当前交易信号
    signals = strategy.generate_trading_signals()
    print("=== 五大板块轮动策略信号 ===")
    print(json.dumps(signals, indent=2, ensure_ascii=False))
    
    # 回测示例
    backtest_result = strategy.backtest_strategy('2020-01-01', '2024-12-31')
    print(f"\n回测结果: 最终净值 {backtest_result['portfolio_values'][-1]:.2f}")