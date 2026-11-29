import React from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';

import Sidebar from './components/Sidebar';
import TopNavbar from './components/TopNavbar';
import LoadingSpinner from './components/LoadingSpinner';

import DashboardPage from './pages/DashboardPage';
import DocumentsPage from './pages/DocumentsPage';
import ChatPage from './pages/ChatPage';
import CompanyResearchPage from './pages/CompanyResearchPage';
import ReportsPage from './pages/ReportsPage';
import OutreachPage from './pages/OutreachPage';
import SettingsPage from './pages/SettingsPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';

import 'bootstrap/dist/css/bootstrap.min.css';
import 'bootstrap-icons/font/bootstrap-icons.css';
import './styles/custom.css';

const ProtectedLayout = () => {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="d-flex align-items-center justify-content-center min-vh-100">
        <LoadingSpinner message="Authenticating enterprise workspace..." />
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  const getPageTitle = (pathname) => {
    if (pathname.includes('/dashboard')) return 'Executive Dashboard';
    if (pathname.includes('/documents')) return 'Document Intelligence & RAG';
    if (pathname.includes('/chat')) return 'AI Sales Copilot Chat';
    if (pathname.includes('/research')) return 'Company Research & Intelligence';
    if (pathname.includes('/reports')) return 'Executive Research Reports';
    if (pathname.includes('/outreach')) return 'AI Outreach Generator';
    if (pathname.includes('/settings')) return 'Workspace Settings';
    return 'AI SDR Copilot';
  };

  return (
    <div className="app-container">
      <Sidebar />
      <div className="main-wrapper">
        <TopNavbar title={getPageTitle(location.pathname)} />
        <main className="main-content">
          <Routes>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/research" element={<CompanyResearchPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/outreach" element={<OutreachPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
};

const App = () => {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/*" element={<ProtectedLayout />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
};

export default App;
