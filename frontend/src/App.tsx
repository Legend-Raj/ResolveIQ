import React, { useEffect } from 'react'
import AgentDashboard from './components/AgentDashboard'

export default function App() {
  useEffect(() => {
    // Check if user is logged in and has appropriate role
    const token = localStorage.getItem('access_token');
    const role = localStorage.getItem('role');

    if (!token) {
      // Not logged in, redirect to login
      window.location.href = '/login.html';
      return;
    }

    // If employee somehow accessed this page, redirect to chatbot
    if (role === 'employee') {
      window.location.href = '/index.html';
      return;
    }

    // Valid agent/admin access
  }, []);

  return <AgentDashboard />
}
