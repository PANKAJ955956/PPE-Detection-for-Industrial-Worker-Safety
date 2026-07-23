import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useNavigate, useLocation } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import LiveCCTV from './pages/LiveCCTV';
import ViolationsHistory from './pages/ViolationsHistory';
import Analytics from './pages/Analytics';
import SystemSettings from './pages/SystemSettings';
import { LayoutDashboard, Video, AlertTriangle, BarChart3, Settings, LogOut, Shield } from 'lucide-react';

const Layout = ({ children }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navItems = [
    { path: '/', label: 'Overview', icon: LayoutDashboard },
    { path: '/live', label: 'Live CCTV', icon: Video },
    { path: '/violations', label: 'Violations Log', icon: AlertTriangle },
    { path: '/analytics', label: 'Analytics', icon: BarChart3 },
    { path: '/settings', label: 'Settings', icon: Settings, roles: ['Admin'] }
  ];

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-darkBg text-gray-200">
      {/* Sidebar Navigation */}
      <aside className="w-64 border-r border-gray-800 bg-[#161B22] flex flex-col justify-between">
        <div>
          {/* Header Branding */}
          <div className="h-16 flex items-center gap-3 px-6 border-b border-gray-800">
            <span className="text-safeGreen font-bold flex items-center gap-2 text-lg font-sans">
              <Shield className="h-6 w-6 fill-current" /> SafetyMonitor
            </span>
          </div>

          {/* Navigation Links */}
          <nav className="mt-6 px-4 space-y-1.5">
            {navItems.map((item) => {
              if (item.roles && (!user || !item.roles.includes(user.role))) {
                return null;
              }
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center gap-3.5 px-4 py-3 rounded-xl text-sm font-semibold tracking-wide transition duration-150 ${
                    isActive
                      ? 'bg-safeGreen/10 text-safeGreen border border-safeGreen/20'
                      : 'text-gray-400 hover:bg-gray-800/20 hover:text-white'
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>

        {/* Footer profile & logout */}
        <div className="p-4 border-t border-gray-800 bg-gray-950/20 space-y-4">
          {user && (
            <div className="px-2">
              <div className="text-sm font-bold text-white leading-none">{user.username}</div>
              <div className="text-xs text-gray-500 mt-1 uppercase font-semibold">{user.role}</div>
            </div>
          )}
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 rounded-xl bg-gray-800 hover:bg-gray-700/80 px-4 py-2.5 text-sm font-semibold text-white transition"
          >
            <LogOut className="h-4 w-4" /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main Screen Content */}
      <main className="flex-1 overflow-y-auto px-8 py-6 h-full">
        {children}
      </main>
    </div>
  );
};

const App = () => {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<Login />} />
          
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Layout>
                  <Dashboard />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/live"
            element={
              <ProtectedRoute>
                <Layout>
                  <LiveCCTV />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/violations"
            element={
              <ProtectedRoute>
                <Layout>
                  <ViolationsHistory />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/analytics"
            element={
              <ProtectedRoute>
                <Layout>
                  <Analytics />
                </Layout>
              </ProtectedRoute>
            }
          />
          <Route
            path="/settings"
            element={
              <ProtectedRoute roles={['Admin']}>
                <Layout>
                  <SystemSettings />
                </Layout>
              </ProtectedRoute>
            }
          />
        </Routes>
      </Router>
    </AuthProvider>
  );
};

export default App;
