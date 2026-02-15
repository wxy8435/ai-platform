import { useEffect, useState } from 'react';
import { Table, Card, Row, Col, Statistic, Select, DatePicker, Space } from 'antd';
import { Column, Pie } from '@ant-design/charts';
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

  const stackedBarData = tokenUsage?.by_period?.flatMap((item: any) => [
    { date: item.period, type: 'Prompt', value: item.prompt_tokens },
    { date: item.period, type: 'Completion', value: item.completion_tokens },
  ]) || [];

  const stackedBarConfig = {
    data: stackedBarData,
    xField: 'date',
    yField: 'value',
    colorField: 'type',
    label: {
      position: 'middle' as const,
    },
  };

  const pieData = Object.entries(summary.by_model || {}).map(([model, data]: [string, any]) => ({
    model,
    tokens: data.tokens || 0,
  }));

  const pieConfig = {
    data: pieData,
    angleField: 'tokens',
    colorField: 'model',
    radius: 0.8,
    label: {
      text: 'model',
      position: 'outside' as const,
    },
    legend: {
      position: 'bottom' as const,
    },
  };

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

      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} lg={12}>
          <Card title="Token 用量趋势（堆叠柱状图）">
            {stackedBarData.length > 0 ? (
              <Column {...stackedBarConfig} height={300} />
            ) : (
              <div style={{ height: 300, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#999' }}>
                暂无数据
              </div>
            )}
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="按模型分布（饼图）">
            {pieData.length > 0 ? (
              <Pie {...pieConfig} height={300} />
            ) : (
              <div style={{ height: 300, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#999' }}>
                暂无数据
              </div>
            )}
          </Card>
        </Col>
      </Row>

      <h2 style={{ marginBottom: 16 }}>请求日志</h2>
      <Table columns={logColumns} dataSource={logs} loading={loading} rowKey="id" />
    </div>
  );
}

export default Usage;
