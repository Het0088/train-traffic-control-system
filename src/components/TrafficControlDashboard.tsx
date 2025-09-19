'use client';

import { useState, useEffect } from 'react';
import SIHDashboard from './SIHDashboard';

interface User {
  id: string;
  name: string;
  role: string;
  token: string;
}

interface TrafficControlDashboardProps {
  user: User | null;
  onLogout: () => void;
}

export default function TrafficControlDashboard({ user, onLogout }: TrafficControlDashboardProps) {
  // Use the new SIH Dashboard component
  return <SIHDashboard user={user} onLogout={onLogout} />;
}