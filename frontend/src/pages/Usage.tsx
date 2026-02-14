import { useEffect, useState } from 'react';
import { Table, Card, Row, Col, Statistic } from 'antd';
import { usageAPI } from '../services/api';

function Usage() {
  const [logs, setLogs] = useState<any[]>([]);
  const [summary, setSummary] = useState<any>({ total_requests: 0, total_tokens: 0, total_cost: 0, by_model: {} });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [logsRes, summaryRes] = await Promise.all([
        usageAPI.logs(100, 0),
        usageAPI.summary(),
      ]);
      setLogs(logsRes.data);
      setSummary(summaryRes.data);
    } catch (error) {
      console.error('Failed to load usage data', error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 60 },
    { title: 'Model', dataIndex: 'model_id', key: 'model_id' },
    { title: 'Prompt Tokens', dataIndex: 'prompt_tokens', key: 'prompt_tokens' },
    { title: 'Completion Tokens', dataIndex: 'completion_tokens', key: 'completion_tokens' },
    { title: 'Total Tokens', dataIndex: 'total_tokens', key: 'total_tokens' },
    { title: '延迟 (ms)', dataIndex: 'latency_ms', key: 'latency_ms' },
    { title: '费用', dataIndex: 'cost', key: 'cost', render: (v: number) => `$${v.toFixed(6)}` },
    { title: '状态', dataIndex: 'status', key: 'status' },
    { title: '时间', dataIndex: 'created_at', key: 'created_at', render: (v: string) => new Date(v).toLocaleString() },
  ];

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>用量统计</h1>
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic title="总请求数" value={summary.total_requests} />
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic title="总 Token 数" value={summary.total_tokens} />
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic title="总费用" value={summary.total_cost} precision={6} prefix="$" />
          </Card>
        </Col>
      </Row>
      <h2 style={{ marginBottom: 16 }}>请求日志</h2>
      <Table columns={columns} dataSource={logs} loading={loading} rowKey="id" />
    </div>
  );
}

export default Usage;
