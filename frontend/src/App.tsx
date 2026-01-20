/**
 * Main Application Component
 * 
 * Handles authentication and renders agent dashboard
 * Redirects based on user role
 * 
 * @author Legend-Raj
 * @github https://github.com/Legend-Raj
 * @project ResolveIQ - AI-Powered Helpdesk System
 */

import React, { useEffect } from 'react';
import AgentDashboard from './components/AgentDashboard';
import './styles.css';

export default function App() {
  useEffect(() => {
    // Check authentication and role
    const token = localStorage.getItem('access_token');
    const role = localStorage.getItem('role');

    if (!token) {
      // Not logged in - redirect to login
      window.location.href = '/login.html';
      return;
    }

    if (role === 'employee') {
      // Employees should use chatbot interface
      window.location.href = '/index.html';
      return;
    }

    // Agent/admin - proceed to dashboard
  }, []);

  return <AgentDashboard />;
}
