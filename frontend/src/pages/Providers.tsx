import { useEffect, useState } from 'react';
import { Table, Button, Modal, Form, Input, Select, Switch, message, Popconfirm, Tag } from 'antd';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { providerAPI, modelAPI } from '../services/api';

const providerTypes = [
  { value: 'openai', label: 'OpenAI' },
  { value: 'ollama', label: 'Ollama' },
  { value: 'zhipu', label: '智谱 AI' },
  { value: 'alibaba', label: '阿里云' },
  { value: 'tencent', label: '腾讯混元' },
  { value: 'moonshot', label: 'Moonshot' },
];

function Providers() {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [form] = Form.useForm();

  const currentUser = JSON.parse(localStorage.getItem('userInfo') || '{}');
  const isAdmin = currentUser.role === 'admin';

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const { data } = await providerAPI.list();
      setData(data);
    } catch (error) {
      message.error('加载失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (values: any) => {
    try {
      if (editingId) {
        await providerAPI.update(editingId, values);
        message.success('更新成功');
      } else {
        await providerAPI.create(values);
        message.success('创建成功');
      }
      setModalVisible(false);
      form.resetFields();
      loadData();
    } catch (error: any) {
      message.error(error.response?.data?.detail || '操作失败');
    }
  };

  const handleEdit = async (record: any) => {
    setEditingId(record.id);
    form.setFieldsValue(record);
    setModalVisible(true);
  };

  const handleDelete = async (id: number) => {
    try {
      await providerAPI.delete(id);
      message.success('删除成功');
      loadData();
    } catch (error: any) {
      message.error(error.response?.data?.detail || '删除失败');
    }
  };

  const canEdit = (record: any) => {
    if (isAdmin) return true;
    return record.user_id === currentUser.id;
  };

  const canDelete = (record: any) => {
    if (isAdmin) return true;
    return record.user_id === currentUser.id;
  };

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 60 },
    { title: '名称', dataIndex: 'name', key: 'name' },
    { title: '显示名称', dataIndex: 'display_name', key: 'display_name' },
    { title: '类型', dataIndex: 'provider_type', key: 'provider_type' },
    { title: 'API Base', dataIndex: 'api_base', key: 'api_base' },
    { title: '启用', dataIndex: 'is_enabled', key: 'is_enabled', render: (v: boolean) => <Tag color={v ? 'green' : 'red'}>{v ? '是' : '否'}</Tag> },
    { title: '操作', key: 'action', width: 120, render: (_: any, record: any) => (
      <>
        {canEdit(record) && (
          <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)} />
        )}
        {canDelete(record) && (
          <Popconfirm title="确认删除?" onConfirm={() => handleDelete(record.id)}>
            <Button type="link" danger icon={<DeleteOutlined />} />
          </Popconfirm>
        )}
      </>
    )},
  ];

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => { setEditingId(null); form.resetFields(); setModalVisible(true); }}>
          新建 Provider
        </Button>
      </div>
      <Table columns={columns} dataSource={data} loading={loading} rowKey="id" />
      <Modal title={editingId ? '编辑 Provider' : '新建 Provider'} open={modalVisible} onCancel={() => setModalVisible(false)} onOk={() => form.submit()}>
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item name="name" label="名称" rules={[{ required: true }]}>
            <Input disabled={!!editingId} />
          </Form.Item>
          <Form.Item name="display_name" label="显示名称" rules={[{ required: true }]}>
            <Input />
          </Form.Item>
          <Form.Item name="provider_type" label="类型" rules={[{ required: true }]}>
            <Select options={providerTypes} />
          </Form.Item>
          <Form.Item name="api_base" label="API Base">
            <Input />
          </Form.Item>
          <Form.Item name="api_key" label="API Key">
            <Input.Password />
          </Form.Item>
          <Form.Item name="is_enabled" label="启用" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}

export default Providers;
