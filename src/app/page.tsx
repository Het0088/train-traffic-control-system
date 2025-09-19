'use client';

import { useState, useEffect } from 'react';
import TrafficControlDashboard from '@/components/TrafficControlDashboard';
import LoginForm from '@/components/LoginForm';

interface User {
  id: string;
  name: string;
  role: string;
  token: string;
}

export default function Home() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    // Check for existing authentication
    const token = localStorage.getItem('authToken');
    if (token) {
      setIsAuthenticated(true);
      setUser({ id: '1', name: 'Section Controller', role: 'controller', token });
    }
  }, []);

  const handleLogin = (userData: User) => {
    setIsAuthenticated(true);
    setUser(userData);
    localStorage.setItem('authToken', userData.token);
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setUser(null);
    localStorage.removeItem('authToken');
  };

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-900 via-blue-800 to-indigo-900 flex items-center justify-center">
        <div className="bg-white/10 backdrop-blur-md rounded-xl p-8 shadow-2xl border border-white/20">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold text-white mb-2">
              AI-Powered Train Traffic Control
            </h1>
            <p className="text-blue-200 text-lg">
              Maximizing Section Throughput Using AI-Powered Precise Train Traffic Control
            </p>
            <p className="text-blue-300 text-sm mt-2">
              Ministry of Railways | Smart India Hackathon 2025
            </p>
          </div>
          <LoginForm onLogin={handleLogin} />
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <TrafficControlDashboard user={user} onLogout={handleLogout} />
    </div>
  );
}
