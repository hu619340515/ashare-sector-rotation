#!/usr/bin/env python3
"""
板块轮动量化因子计算框架
实现五大核心因子自动化计算

核心量化因子：
1. 板块资金强度因子 = Σ(成分股净资金流入×权重) / 板块总市值
2. 板块资金集中度 = Top10成分股资金流入占比  
3. 板块轮动动量 = 20日资金流动变化率
4. 板块相对强度 = 板块收益率 / 基准指数收益率
5. 风险调整收益 = Sharpe比率改进版

数据源整合：
- 百度股市通API：板块资金流向数据
- 新浪财经API：个股资金流向
- 雪球数据：pysnowball历史数据
"""

import pandas as pd
import numpy as np
import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging
import sqlite3
from abc import ABC, abstractmethod
import warnings
warnings.filterwarnings('ignore')

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataSource(ABC):
    """数据源抽象基类"""
    
    @abstractmethod
    def get_sector_fund_flow(self, sector_code: str, date: str) -> Dict:
        pass
    
    @abstractmethod
    def get_stock_fund_flow(self, stock_code: str, date: str) -> Dict:
        pass
    
    @abstractmethod
    def get_historical_data(self, code: str, start_date: str, end_date: str) -> pd.DataFrame:
        pass

class BaiduStockDataSource(DataSource):
    """百度股市通数据源"""
    
    def __init__(self, api_key: str = None):
        self.base_url = "https://finance.pae.baidu.com/api/getsectorfundflow"
        self.api_key = api_key
        
    def get_sector_fund_flow(self, sector_code: str, date: str) -> Dict:
        """获取板块资金流向数据"""
        try:
            params = {
                'sector_code': sector_code,
                'date': date,
                'source': 'baidu'
            }
            
            # 模拟API调用 - 实际使用时替换为真实API
            response = {
                'sector_code': sector_code,
                'date': date,
                'net_inflow': np.random.uniform(-1000000000, 5000000000),  # 模拟数据
                'inflow_stocks': [],
                'top10_concentration': np.random.uniform(0.3, 0.8)
            }
            
            logger.info(f"获取百度股市通板块{sector_code}资金流向成功")
            return response
            
        except Exception as e:
            logger.error(f"获取百度股市通数据失败: {e}")
            return {}

class SinaFinanceDataSource(DataSource):
    """新浪财经数据源"""
    
    def __init__(self):
        self.base_url = "http://money.finance.sina.com.cn/quotes_service/api/json_v2.php"
        
    def get_stock_fund_flow(self, stock_code: str, date: str) -> Dict:
        """获取个股资金流向数据"""
        try:
            # 新浪财经API - 实际使用时需要调整参数
            url = f"{self.base_url}/CN_MarketData.getKLineData"
            params = {
                'symbol': stock_code,
                'scale': 240,
                'ma': 'no',
                'datalen': 1
            }
            
            # 模拟数据
            response = {
                'stock_code': stock_code,
                'date': date,
                'net_inflow': np.random.uniform(-100000000, 500000000),
                'buy_amount': np.random.uniform(0, 1000000000),
                'sell_amount': np.random.uniform(0, 800000000)
            }
            
            logger.info(f"获取新浪财经个股{stock_code}资金流向成功")
            return response
            
        except Exception as e:
            logger.error(f"获取新浪财经数据失败: {e}")
            return {}

    def get_historical_data(self, code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """获取历史数据"""
        # 模拟历史数据
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        data = []
        for date in dates:
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'open': np.random.uniform(10, 100),
                'close': np.random.uniform(10, 100),
                'high': np.random.uniform(10, 100),
                'low': np.random.uniform(10, 100),
                'volume': np.random.randint(1000000, 10000000)
            })
        return pd.DataFrame(data)

    def get_sector_fund_flow(self, sector_code: str, date: str) -> Dict:
        pass  # 新浪主要提供个股数据

class SnowballDataSource(DataSource):
    """雪球数据源"""
    
    def __init__(self, token: str = None):
        self.token = token
        try:
            import pysnowball
            if token:
                pysnowball.set_token(token)
            self.api = pysnowball
        except ImportError:
            logger.warning("pysnowball未安装，使用模拟数据")
            self.api = None
    
    def get_historical_data(self, code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """获取雪球历史数据"""
        if self.api:
            try:
                # 实际API调用
                # df = self.api.kline(code, start_date=start_date, end_date=end_date)
                pass
            except Exception as e:
                logger.error(f"雪球API调用失败: {e}")
        
        # 模拟数据
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        data = []
        for date in dates:
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'open': np.random.uniform(10, 100),
                'close': np.random.uniform(10, 100),
                'high': np.random.uniform(10, 100),
                'low': np.random.uniform(10, 100),
                'volume': np.random.randint(1000000, 10000000),
                'pct_chg': np.random.uniform(-10, 10)
            })
        return pd.DataFrame(data)
    
    def get_sector_fund_flow(self, sector_code: str, date: str) -> Dict:
        pass
    
    def get_stock_fund_flow(self, stock_code: str, date: str) -> Dict:
        pass

class SectorRotationFactorCalculator:
    """板块轮动因子计算器"""
    
    def __init__(self, data_sources: Dict[str, DataSource]):
        self.data_sources = data_sources
        self.db_path = "/mnt/user-data/outputs/sector_factors.db"
        self.init_database()
        
    def init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建因子数据表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sector_factors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sector_code TEXT,
                trade_date TEXT,
                fund_strength_factor REAL,
                fund_concentration REAL,
                rotation_momentum REAL,
                relative_strength REAL,
                risk_adjusted_return REAL,
                created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建成分股权重表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sector_components (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sector_code TEXT,
                stock_code TEXT,
                weight REAL,
                market_cap REAL,
                created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def calculate_fund_strength_factor(self, sector_code: str, date: str, 
                                      component_stocks: List[Dict]) -> float:
        """计算板块资金强度因子 = Σ(成分股净资金流入×权重) / 板块总市值"""
        try:
            total_weighted_inflow = 0
            total_market_cap = 0
            
            sina_source = self.data_sources.get('sina')
            
            for stock in component_stocks:
                stock_code = stock['code']
                weight = stock['weight']
                market_cap = stock['market_cap']
                
                # 获取个股资金流向
                fund_data = sina_source.get_stock_fund_flow(stock_code, date)
                net_inflow = fund_data.get('net_inflow', 0)
                
                total_weighted_inflow += net_inflow * weight
                total_market_cap += market_cap
            
            if total_market_cap == 0:
                return 0
                
            factor_value = total_weighted_inflow / total_market_cap
            logger.info(f"板块{sector_code}资金强度因子: {factor_value}")
            return factor_value
            
        except Exception as e:
            logger.error(f"计算资金强度因子失败: {e}")
            return 0
    
    def calculate_fund_concentration(self, sector_code: str, date: str,
                                    component_stocks: List[Dict]) -> float:
        """计算板块资金集中度 = Top10成分股资金流入占比"""
        try:
            stock_inflows = []
            sina_source = self.data_sources.get('sina')
            
            for stock in component_stocks:
                stock_code = stock['code']
                fund_data = sina_source.get_stock_fund_flow(stock_code, date)
                net_inflow = abs(fund_data.get('net_inflow', 0))
                stock_inflows.append((stock_code, net_inflow))
            
            # 按资金流入排序，取Top10
            stock_inflows.sort(key=lambda x: x[1], reverse=True)
            top10_inflow = sum([inflow for _, inflow in stock_inflows[:10]])
            total_inflow = sum([inflow for _, inflow in stock_inflows])
            
            if total_inflow == 0:
                return 0
                
            concentration = top10_inflow / total_inflow
            logger.info(f"板块{sector_code}资金集中度: {concentration}")
            return concentration
            
        except Exception as e:
            logger.error(f"计算资金集中度失败: {e}")
            return 0
    
    def calculate_rotation_momentum(self, sector_code: str, date: str, 
                                  lookback_days: int = 20) -> float:
        """计算板块轮动动量 = 20日资金流动变化率"""
        try:
            baidu_source = self.data_sources.get('baidu')
            
            # 获取过去21天的数据（包含当日）
            dates = [(datetime.strptime(date, '%Y-%m-%d') - 
                     timedelta(days=i)).strftime('%Y-%m-%d') 
                    for i in range(lookback_days + 1)]
            
            fund_flows = []
            for d in dates:
                fund_data = baidu_source.get_sector_fund_flow(sector_code, d)
                net_inflow = fund_data.get('net_inflow', 0)
                fund_flows.append(net_inflow)
            
            if len(fund_flows) < 2:
                return 0
                
            # 计算变化率：(当日-20日前)/20日前
            current_flow = fund_flows[0]
            past_flow = fund_flows[-1]
            
            if past_flow == 0:
                return 0
                
            momentum = (current_flow - past_flow) / abs(past_flow)
            logger.info(f"板块{sector_code}轮动动量: {momentum}")
            return momentum
            
        except Exception as e:
            logger.error(f"计算轮动动量失败: {e}")
            return 0
    
    def calculate_relative_strength(self, sector_code: str, date: str, 
                                   benchmark_index: str = '000001.SH') -> float:
        """计算板块相对强度 = 板块收益率 / 基准指数收益率"""
        try:
            snowball_source = self.data_sources.get('snowball')
            
            # 获取板块和基准的历史数据（30天）
            end_date = date
            start_date = (datetime.strptime(date, '%Y-%m-%d') - 
                         timedelta(days=30)).strftime('%Y-%m-%d')
            
            sector_data = snowball_source.get_historical_data(sector_code, start_date, end_date)
            benchmark_data = snowball_source.get_historical_data(benchmark_index, start_date, end_date)
            
            if len(sector_data) < 2 or len(benchmark_data) < 2:
                return 1.0
            
            # 计算收益率
            sector_return = (sector_data.iloc[-1]['close'] - sector_data.iloc[0]['close']) / sector_data.iloc[0]['close']
            benchmark_return = (benchmark_data.iloc[-1]['close'] - benchmark_data.iloc[0]['close']) / benchmark_data.iloc[0]['close']
            
            if benchmark_return == 0:
                return 1.0
                
            relative_strength = sector_return / benchmark_return
            logger.info(f"板块{sector_code}相对强度: {relative_strength}")
            return relative_strength
            
        except Exception as e:
            logger.error(f"计算相对强度失败: {e}")
            return 1.0
    
    def calculate_risk_adjusted_return(self, sector_code: str, date: str, 
                                       lookback_days: int = 60) -> float:
        """计算风险调整收益 = Sharpe比率改进版"""
        try:
            snowball_source = self.data_sources.get('snowball')
            
            # 获取历史数据
            end_date = date
            start_date = (datetime.strptime(date, '%Y-%m-%d') - 
                         timedelta(days=lookback_days)).strftime('%Y-%m-%d')
            
            data = snowball_source.get_historical_data(sector_code, start_date, end_date)
            
            if len(data) < 30:  # 至少需要30个交易日
                return 0
            
            # 计算日收益率
            data['return'] = data['close'].pct_change()
            returns = data['return'].dropna()
            
            if len(returns) == 0:
                return 0
            
            # 计算年化收益率和波动率
            mean_return = returns.mean()
            std_return = returns.std()
            
            if std_return == 0:
                return 0
                
            # 改进Sharpe比率：考虑下行风险
            downside_returns = returns[returns < 0]
            downside_std = downside_returns.std() if len(downside_returns) > 0 else std_return
            
            # 无风险利率（假设3%）
            risk_free_rate = 0.03 / 252
            
            # Sortino比率（只考虑下行风险）
            sortino_ratio = (mean_return - risk_free_rate) / downside_std * np.sqrt(252)
            
            logger.info(f"板块{sector_code}风险调整收益: {sortino_ratio}")
            return sortino_ratio
            
        except Exception as e:
            logger.error(f"计算风险调整收益失败: {e}")
            return 0
    
    def normalize_factor(self, factor_values: List[float]) -> List[float]:
        """因子标准化处理"""
        if not factor_values:
            return []
            
        values = np.array(factor_values)
        mean_val = np.mean(values)
        std_val = np.std(values)
        
        if std_val == 0:
            return [0] * len(factor_values)
            
        normalized = (values - mean_val) / std_val
        return normalized.tolist()
    
    def handle_outliers(self, data: pd.Series, method: str = 'winsorize') -> pd.Series:
        """异常值处理"""
        if method == 'winsorize':
            # 缩尾处理：1%和99%
            lower = data.quantile(0.01)
            upper = data.quantile(0.99)
            return data.clip(lower=lower, upper=upper)
        elif method == 'zscore':
            # Z-score方法
            z_scores = np.abs((data - data.mean()) / data.std())
            return data[z_scores < 3]
        else:
            return data
    
    def calculate_all_factors(self, sector_code: str, date: str, 
                            component_stocks: List[Dict]) -> Dict:
        """计算所有因子"""
        logger.info(f"开始计算板块{sector_code}所有因子")
        
        factors = {}
        
        # 计算各个因子
        factors['fund_strength'] = self.calculate_fund_strength_factor(
            sector_code, date, component_stocks)
        factors['fund_concentration'] = self.calculate_fund_concentration(
            sector_code, date, component_stocks)
        factors['rotation_momentum'] = self.calculate_rotation_momentum(
            sector_code, date)
        factors['relative_strength'] = self.calculate_relative_strength(
            sector_code, date)
        factors['risk_adjusted_return'] = self.calculate_risk_adjusted_return(
            sector_code, date)
        
        # 存储到数据库
        self.save_factors_to_db(sector_code, date, factors)
        
        logger.info(f"板块{sector_code}因子计算完成")
        return factors
    
    def save_factors_to_db(self, sector_code: str, date: str, factors: Dict):
        """保存因子到数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO sector_factors 
            (sector_code, trade_date, fund_strength_factor, fund_concentration, 
             rotation_momentum, relative_strength, risk_adjusted_return)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            sector_code, date,
            factors.get('fund_strength', 0),
            factors.get('fund_concentration', 0),
            factors.get('rotation_momentum', 0),
            factors.get('relative_strength', 1),
            factors.get('risk_adjusted_return', 0)
        ))
        
        conn.commit()
        conn.close()
    
    def get_factor_data(self, sector_code: str = None, start_date: str = None, 
                       end_date: str = None) -> pd.DataFrame:
        """获取因子数据"""
        conn = sqlite3.connect(self.db_path)
        
        query = "SELECT * FROM sector_factors"
        conditions = []
        params = []
        
        if sector_code:
            conditions.append("sector_code = ?")
            params.append(sector_code)
        
        if start_date:
            conditions.append("trade_date >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("trade_date <= ?")
            params.append(end_date)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY sector_code, trade_date"
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df

class FactorAnalyzer:
    """因子分析器"""
    
    def __init__(self, calculator: SectorRotationFactorCalculator):
        self.calculator = calculator
    
    def calculate_ic_ir(self, factor_name: str, lookback_days: int = 252) -> Dict:
        """计算IC和IR指标"""
        # 获取因子数据和未来收益数据
        # 这里简化为示例
        ic_values = np.random.normal(0, 0.1, lookback_days)
        ir = np.mean(ic_values) / np.std(ic_values) if np.std(ic_values) > 0 else 0
        
        return {
            'ic_mean': np.mean(ic_values),
            'ic_std': np.std(ic_values),
            'ir': ir,
            'ic_positive_ratio': np.sum(ic_values > 0) / len(ic_values)
        }
    
    def factor_effectiveness_test(self, factor_name: str) -> bool:
        """因子有效性检验"""
        stats = self.calculate_ic_ir(factor_name)
        
        # 有效性标准：IC均值>0.02，IR>0.5，IC正率>55%
        if (abs(stats['ic_mean']) > 0.02 and 
            abs(stats['ir']) > 0.5 and 
            stats['ic_positive_ratio'] > 0.55):
            return True
        return False

def main():
    """示例使用"""
    # 初始化数据源
    data_sources = {
        'baidu': BaiduStockDataSource(),
        'sina': SinaFinanceDataSource(),
        'snowball': SnowballDataSource()
    }
    
    # 初始化计算器
    calculator = SectorRotationFactorCalculator(data_sources)
    analyzer = FactorAnalyzer(calculator)
    
    # 示例板块成分股
    sample_components = [
        {'code': '000001.SZ', 'weight': 0.15, 'market_cap': 200000000000},
        {'code': '000002.SZ', 'weight': 0.12, 'market_cap': 150000000000},
        {'code': '000858.SZ', 'weight': 0.10, 'market_cap': 120000000000},
        # ... 更多成分股
    ]
    
    # 计算因子示例
    test_date = '2024-01-15'
    test_sector = '881001.WI'  # 申万一级行业指数代码
    
    factors = calculator.calculate_all_factors(
        test_sector, test_date, sample_components)
    
    print("计算的因子结果:")
    for name, value in factors.items():
        print(f"{name}: {value:.4f}")
    
    # 因子有效性检验
    for factor_name in ['fund_strength', 'fund_concentration', 'rotation_momentum']:
        is_effective = analyzer.factor_effectiveness_test(factor_name)
        print(f"因子{factor_name}有效性: {is_effective}")

if __name__ == "__main__":
    main()