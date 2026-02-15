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
  const [avatarUrl, setAvatarUrl] = useState<string>('');

  useEffect(() => {
    const user = JSON.parse(localStorage.getItem('userInfo') || '{}');
    if (user.id) {
      userAPI.get(user.id).then((res) => {
        setUserInfo(res.data);
        setAvatarUrl(res.data.avatar || '');
        form.setFieldsValue(res.data);
      });
    }
  }, [form]);

  const handleSubmit = async (values: any) => {
    if (!userInfo) return;
    setLoading(true);
    try {
      const updateData = {
        phone: values.phone,
        email: values.email,
        avatar: avatarUrl,
      };
      await userAPI.update(userInfo.id, updateData);
      localStorage.setItem('userInfo', JSON.stringify({ ...userInfo, ...updateData }));
      message.success('更新成功');
    } catch (error: any) {
      message.error(error.response?.data?.detail || '更新失败');
    } finally {
      setLoading(false);
    }
  };

  const beforeUpload = (file: File) => {
    const isImage = file.type.startsWith('image/');
    if (!isImage) {
      message.error('只能上传图片文件');
      return false;
    }
    const isLt2M = file.size / 1024 / 1024 < 2;
    if (!isLt2M) {
      message.error('图片大小不能超过 2MB');
      return false;
    }
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => {
      const result = reader.result as string;
      setAvatarUrl(result);
      message.success('头像已更新，请点击保存');
    };
    return false;
  };

  return (
    <Card title="个人资料">
      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
        initialValues={userInfo || {}}
      >
        <Form.Item label="头像预览">
          <div style={{ marginBottom: 16 }}>
            <Avatar 
              size={100} 
              src={avatarUrl} 
              icon={!avatarUrl ? <UserOutlined /> : undefined} 
            />
          </div>
          <Upload
            showUploadList={false}
            beforeUpload={beforeUpload}
            accept="image/*"
          >
            <Button icon={<UploadOutlined />}>更换头像</Button>
          </Upload>
        </Form.Item>

        <Form.Item label="头像URL" name="avatarUrl">
          <Input 
            placeholder="或直接输入头像URL" 
            value={avatarUrl}
            onChange={(e) => setAvatarUrl(e.target.value)}
          />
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
