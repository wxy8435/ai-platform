import { useEffect, useState } from 'react';
import { Table, Card, Row, Col, Statistic, Select, DatePicker, Space } from 'antd';
import { usageAPI, keyAPI } from '../services/api';

const { RangePicker } = DatePicker;

function Usage() {
  const [logs, setLogs] = useState<any[]>([]);
  const [summary, setSummary] = useState<any>({ total_requests: 0, total_tokens: 0, total_cost: 0, by_model: {} });
  const [tokenUsage, setTokenUsage] = useState<any>(null);
  const [keys, setKeys] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState<any>({});

  useEffect(() => {
    loadKeys();
  }, []);

  useEffect(() => {
    loadData();
  }, [filters]);

  const loadKeys = async () => {
    try {
      const res = await keyAPI.list();
      setKeys(res.data);
    } catch (error) {
      console.error('Failed to load keys', error);
    }
  };

  const loadData = async () => {
    setLoading(true);
    try {
      const params: any = {};
      if (filters.api_key_id) {
        params.api_key_id = filters.api_key_id;
      }
      if (filters.dateRange?.[0]) {
        params.start_date = filters.dateRange[0].format('YYYY-MM-DD');
      }
      if (filters.dateRange?.[1]) {
        params.end_date = filters.dateRange[1].format('YYYY-MM-DD');
      }

      const [logsRes, summaryRes, tokenRes] = await Promise.all([
        usageAPI.logs(100, 0, params),
        usageAPI.summary(params),
        usageAPI.tokens({ ...params, group_by: 'day' }),
      ]);
      
      const summaryData = summaryRes.data;
      setLogs(logsRes.data);
      setSummary({
        ...summaryData,
        total_cost: parseFloat(summaryData.total_cost) || 0
      });
      setTokenUsage(tokenRes.data);
    } catch (error) {
      console.error('Failed to load usage data', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (key: string, value: any) => {
    setFilters((prev: any) => ({ ...prev, [key]: value }));
  };

  const logColumns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 60 },
    { title: 'Model', dataIndex: 'model_id', key: 'model_id' },
    { title: 'Prompt Tokens', dataIndex: 'prompt_tokens', key: 'prompt_tokens' },
    { title: 'Completion Tokens', dataIndex: 'completion_tokens', key: 'completion_tokens' },
    { title: 'Total Tokens', dataIndex: 'total_tokens', key: 'total_tokens' },
    { title: '延迟 (ms)', dataIndex: 'latency_ms', key: 'latency_ms' },
    { title: '费用', dataIndex: 'cost', key: 'cost', render: (v: number) => `$${Number(v || 0).toFixed(6)}` },
    { title: '状态', dataIndex: 'status', key: 'status' },
    { title: '时间', dataIndex: 'created_at', key: 'created_at', render: (v: string) => new Date(v).toLocaleString() },
  ];

  const chartData = tokenUsage?.by_period || [];

  return (
    <div>
      <h1 style={{ marginBottom: 24 }}>用量统计</h1>
      
      <Space style={{ marginBottom: 16 }} wrap>
        <Select
          placeholder="选择 API Key"
          style={{ width: 200 }}
          allowClear
          value={filters.api_key_id}
          onChange={(v) => handleFilterChange('api_key_id', v)}
        >
          {keys.map((k: any) => (
            <Select.Option key={k.id} value={k.id}>
              {k.name || k.key_prefix}
            </Select.Option>
          ))}
        </Select>
        <RangePicker 
          value={filters.dateRange}
          onChange={(dates) => handleFilterChange('dateRange', dates)}
        />
      </Space>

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
            <Statistic title="总费用" value={summary.total_cost} prefix="$" />
          </Card>
        </Col>
      </Row>

      {chartData.length > 0 && (
        <>
          <h2 style={{ marginBottom: 16 }}>Token 用量趋势</h2>
          <Card style={{ marginBottom: 24 }}>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr>
                    <th style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'left' }}>日期</th>
                    <th style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'right' }}>Prompt Tokens</th>
                    <th style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'right' }}>Completion Tokens</th>
                    <th style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'right' }}>Total Tokens</th>
                    <th style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'right' }}>费用 ($)</th>
                  </tr>
                </thead>
                <tbody>
                  {chartData.map((item: any, idx: number) => (
                    <tr key={idx}>
                      <td style={{ border: '1px solid #f0f0f0', padding: '8px' }}>{item.period}</td>
                      <td style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'right' }}>{item.prompt_tokens}</td>
                      <td style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'right' }}>{item.completion_tokens}</td>
                      <td style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'right' }}>{item.total_tokens}</td>
                      <td style={{ border: '1px solid #f0f0f0', padding: '8px', textAlign: 'right' }}>${item.cost?.toFixed(6)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}

      {Object.keys(summary.by_model || {}).length > 0 && (
        <>
          <h2 style={{ marginBottom: 16 }}>按模型分布</h2>
          <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
            {Object.entries(summary.by_model).map(([model, data]: [string, any]) => (
              <Col xs={24} sm={12} md={8} key={model}>
                <Card title={model}>
                  <Statistic title="Token 数" value={data.tokens || 0} />
                  <Statistic title="费用" value={Number(data.cost || 0).toFixed(4)} prefix="$" />
                </Card>
              </Col>
            ))}
          </Row>
        </>
      )}

      <h2 style={{ marginBottom: 16 }}>请求日志</h2>
      <Table columns={logColumns} dataSource={logs} loading={loading} rowKey="id" />
    </div>
  );
}

export default Usage;
