import { useState, useEffect } from 'react';
import { Card, Form, Input, Button, Avatar, Upload, message } from 'antd';
import { UserOutlined, UploadOutlined } from '@ant-design/icons';
import { userAPI } from '../services/api';

interface UserInfo {
  id: number;
  username: string;
  email: string | null;
  phone: string;
  avatar: string | null;
  role: string;
  is_active: boolean;
  created_at: string;
}

function Profile() {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [userInfo, setUserInfo] = useState<UserInfo | null>(null);

  useEffect(() => {
    const user = JSON.parse(localStorage.getItem('userInfo') || '{}');
    if (user.id) {
      userAPI.get(user.id).then((res) => {
        setUserInfo(res.data);
        form.setFieldsValue(res.data);
      });
    }
  }, [form]);

  const handleSubmit = async (values: any) => {
    if (!userInfo) return;
    setLoading(true);
    try {
      await userAPI.update(userInfo.id, values);
      localStorage.setItem('userInfo', JSON.stringify({ ...userInfo, ...values }));
      message.success('更新成功');
    } catch (error: any) {
      message.error(error.response?.data?.detail || '更新失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card title="个人资料">
      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
        initialValues={userInfo || {}}
      >
        <Form.Item label="头像" name="avatar">
          <Upload showUploadList={false}>
            <Button icon={<UploadOutlined />}>更换头像</Button>
          </Upload>
        </Form.Item>

        <Form.Item label="用户名" name="username">
          <Input disabled />
        </Form.Item>

        <Form.Item label="手机号" name="phone" rules={[{ required: true, message: '请输入手机号' }]}>
          <Input />
        </Form.Item>

        <Form.Item label="邮箱" name="email">
          <Input type="email" />
        </Form.Item>

        <Form.Item label="角色" name="role">
          <Input disabled />
        </Form.Item>

        <Form.Item>
          <Button type="primary" htmlType="submit" loading={loading}>
            保存修改
          </Button>
        </Form.Item>
      </Form>
    </Card>
  );
}

export default Profile;
