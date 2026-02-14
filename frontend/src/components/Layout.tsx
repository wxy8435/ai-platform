import { Layout, Menu } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DashboardOutlined,
  CloudServerOutlined,
  KeyOutlined,
  BarChartOutlined,
  LogoutOutlined,
} from '@ant-design/icons';

const { Sider, Header } = Layout;

interface AppLayoutProps {
  children: React.ReactNode;
}

const menuItems = [
  { key: '/dashboard', icon: <DashboardOutlined />, label: '仪表盘' },
  { key: '/providers', icon: <CloudServerOutlined />, label: 'Provider 管理' },
  { key: '/keys', icon: <KeyOutlined />, label: 'API Key' },
  { key: '/usage', icon: <BarChartOutlined />, label: '用量统计' },
];

function AppLayout({ children }: AppLayoutProps) {
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.href = '/login';
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider theme="dark" breakpoint="lg" collapsedWidth="0">
        <div style={{ height: 64, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', fontSize: 18, fontWeight: 'bold' }}>
          AI Platform
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
        <div style={{ position: 'absolute', bottom: 50, width: '100%', padding: '0 24px' }}>
          <Menu
            theme="dark"
            mode="inline"
            items={[{ key: 'logout', icon: <LogoutOutlined />, label: '退出登录' }]}
            onClick={handleLogout}
          />
        </div>
      </Sider>
      <Layout>
        <Header style={{ background: '#fff', padding: '0 24px', display: 'flex', alignItems: 'center', justifyContent: 'flex-end' }}>
          <span>用户</span>
        </Header>
        {children}
      </Layout>
    </Layout>
  );
}

export default AppLayout;
