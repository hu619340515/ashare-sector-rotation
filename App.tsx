import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Layout, Menu, Card, Row, Col, Spin, Alert } from 'antd'
import { 
  DashboardOutlined, 
  BarChartOutlined, 
  WarningOutlined, 
  HistoryOutlined,
  SettingOutlined 
} from '@ant-design/icons'
import SectorRanking from './components/SectorRanking'
import SectorDetail from './components/SectorDetail'
import AlertPanel from './components/AlertPanel'
import HistoryComparison from './components/HistoryComparison'
import RealTimeData from './components/RealTimeData'
import './App.css'

const { Header, Sider, Content } = Layout

interface Alert {
  id: string
  sector: string
  message: string
  level: 'warning' | 'error' | 'info'
  timestamp: Date
}

function App() {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedSector, setSelectedSector] = useState('tech')

  useEffect(() => {
    // Simulate loading real-time data
    setTimeout(() => setLoading(false), 2000)
    
    // Simulate alert generation
    const interval = setInterval(() => {
      if (Math.random() > 0.7) {
        const sectors = ['livestock', 'realestate', 'tech', 'medical', 'energy']
        const levels = ['warning', 'error', 'info'] as const
        const messages = [
          '资金流入异常增长',
          '集中度突破阈值',
          '轮动动量急剧变化',
          '资金流出加速',
          '异常波动检测'
        ]
        
        const newAlert: Alert = {
          id: Date.now().toString(),
          sector: sectors[Math.floor(Math.random() * sectors.length)],
          message: messages[Math.floor(Math.random() * messages.length)],
          level: levels[Math.floor(Math.random() * levels.length)],
          timestamp: new Date()
        }
        
        setAlerts(prev => [newAlert, ...prev.slice(0, 9)])
      }
    }, 10000)

    return () => clearInterval(interval)
  }, [])

  const menuItems = [
    { key: 'dashboard', icon: <DashboardOutlined />, label: '实时监控' },
    { key: 'ranking', icon: <BarChartOutlined />, label: '板块排名' },
    { key: 'alerts', icon: <WarningOutlined />, label: '预警中心' },
    { key: 'history', icon: <HistoryOutlined />, label: '历史对比' },
    { key: 'settings', icon: <SettingOutlined />, label: '系统设置' }
  ]

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-dark-900">
        <Spin size="large" tip="正在连接数据源...">
          <div className="p-8 glass-effect rounded-lg">
            <div className="text-primary font-mono">初始化监控系统中...</div>
          </div>
        </Spin>
      </div>
    )
  }

  return (
    <Router>
      <Layout className="min-h-screen bg-dark-900">
        <Sider 
          theme="dark" 
          className="bg-dark-800 border-r border-gray-700"
          width={250}
        >
          <div className="p-6 text-center border-b border-gray-700">
            <h1 className="text-xl font-bold text-primary font-mono">
              资金流向监控
            </h1>
            <p className="text-sm text-gray-400 mt-2">Sector Flow Monitor</p>
          </div>
          <Menu
            theme="dark"
            mode="inline"
            selectedKeys={['dashboard']}
            items={menuItems}
            className="border-none bg-transparent"
          />
        </Sider>
        
        <Layout>
          <Header className="bg-dark-800 border-b border-gray-700 px-6 flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="text-lg font-semibold text-white">实时监控仪表板</div>
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-success rounded-full animate-pulse"></div>
                <span className="text-sm text-gray-400">数据连接正常</span>
              </div>
            </div>
            <div className="text-sm text-gray-400">
              {new Date().toLocaleString('zh-CN')}
            </div>
          </Header>
          
          <Content className="p-6">
            <Routes>
              <Route path="/" element={<RealTimeData alerts={alerts} />} />
              <Route path="/ranking" element={<SectorRanking />} />
              <Route path="/alerts" element={<AlertPanel alerts={alerts} />} />
              <Route path="/history" element={<HistoryComparison />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
    </Router>
  )
}

export default App