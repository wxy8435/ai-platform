import { useEffect, useState } from 'react';
import { Card, Row, Col, Statistic } from 'antd';
import { CloudServerOutlined, KeyOutlined, BarChartOutlined, UserOutlined } from '@ant-design/icons';
import { providerAPI, keyAPI, usageAPI } from '../services/api';

function Dashboard() {
  const [stats, setStats] = useState({
    providers: 0,
    keys: 0,
    totalRequests: 0,
    totalCost: 0,
  });

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      const [providersRes, keysRes, usageRes] = await Promise.all([
        providerAPI.list(),
        keyAPI.list(),
        usageAPI.summary(),
      ]);
      setStats({
        providers: providersRes.data.length,
        keys: keysRes.data.length,
        totalRequests: usageRes.data.total_requests,
        totalCost: usageRes.data.total_cost,
      });
    } catch (error) {
      console.error('Failed to load stats', error);
    }
  };

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>仪表盘</h1>
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic title="Provider 数量" value={stats.providers} prefix={<CloudServerOutlined />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic title="API Key 数量" value={stats.keys} prefix={<KeyOutlined />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic title="总请求数" value={stats.totalRequests} prefix={<BarChartOutlined />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic title="总费用" value={stats.totalCost} prefix={<UserOutlined />} precision={6} prefix="$" />
          </Card>
        </Col>
      </Row>
    </div>
  );
}

export default Dashboard;
