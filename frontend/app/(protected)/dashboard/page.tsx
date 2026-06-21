'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useAuth } from '@/lib/auth';
import { emissionsAPI, gamificationAPI } from '@/lib/api';

interface EmissionSummary {
  total_emission: number;
  weekly_emission: number;
  monthly_emission: number;
  transport_emission: number;
  food_emission: number;
  energy_emission: number;
}

interface UserStats {
  points: number;
  streak_days: number;
  longest_streak: number;
  badges: { id: string; name: string; description: string; icon: string; earned: boolean }[];
}

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const [summary, setSummary] = useState<EmissionSummary | null>(null);
  const [stats, setStats] = useState<UserStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [summaryRes, statsRes] = await Promise.all([
        emissionsAPI.getSummary(),
        gamificationAPI.getStats(),
      ]);
      setSummary(summaryRes.data);
      setStats(statsRes.data);
    } catch (error) {
      console.error('Failed to fetch data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCheckIn = async () => {
    try {
      await gamificationAPI.checkIn();
      fetchData();
      alert('Check-in successful!');
    } catch (error: any) {
      alert(error.response?.data?.detail || 'Check-in failed');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <Link href="/dashboard" className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-primary-500 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold">C</span>
            </div>
            <span className="text-xl font-bold text-primary-700">CarbonTrace</span>
          </Link>
          <nav className="flex items-center space-x-6">
            <Link href="/dashboard" className="text-primary-600 font-medium">
              Dashboard
            </Link>
            <Link href="/track" className="text-gray-600 hover:text-primary-600">
              Track
            </Link>
            <Link href="/analytics" className="text-gray-600 hover:text-primary-600">
              Analytics
            </Link>
            <Link href="/recommendations" className="text-gray-600 hover:text-primary-600">
              Recommendations
            </Link>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">Hi, {user?.name}</span>
              <button
                onClick={async () => await logout()}
                className="text-sm text-gray-600 hover:text-red-600"
              >
                Logout
              </button>
            </div>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-gray-900">Welcome back, {user?.name}!</h1>
          <p className="text-gray-600">Here's your carbon footprint overview</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          {/* Total Emissions */}
          <div className="bg-white p-6 rounded-xl shadow-md">
            <div className="text-sm text-gray-500 mb-1">Total Emissions</div>
            <div className="text-3xl font-bold text-gray-900">
              {summary?.total_emission?.toFixed(1) || 0} <span className="text-sm font-normal text-gray-500">kg CO₂</span>
            </div>
          </div>

          {/* Weekly */}
          <div className="bg-white p-6 rounded-xl shadow-md">
            <div className="text-sm text-gray-500 mb-1">This Week</div>
            <div className="text-3xl font-bold text-primary-500">
              {summary?.weekly_emission?.toFixed(1) || 0} <span className="text-sm font-normal text-gray-500">kg</span>
            </div>
          </div>

          {/* Points */}
          <div className="bg-white p-6 rounded-xl shadow-md">
            <div className="text-sm text-gray-500 mb-1">Points</div>
            <div className="text-3xl font-bold text-amber-500">
              {stats?.points || 0}
            </div>
          </div>

          {/* Streak */}
          <div className="bg-white p-6 rounded-xl shadow-md">
            <div className="text-sm text-gray-500 mb-1">Current Streak</div>
            <div className="text-3xl font-bold text-orange-500">
              {stats?.streak_days || 0} <span className="text-sm font-normal text-gray-500">days</span>
            </div>
          </div>
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {/* Emission Breakdown */}
          <div className="bg-white p-6 rounded-xl shadow-md">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Emission Breakdown</h2>
            <div className="space-y-4">
              <BreakdownItem
                label="Transport"
                value={summary?.transport_emission || 0}
                color="bg-blue-500"
                percentage={
                  summary?.total_emission
                    ? ((summary.transport_emission / summary.total_emission) * 100).toFixed(0)
                    : 0
                }
              />
              <BreakdownItem
                label="Food"
                value={summary?.food_emission || 0}
                color="bg-amber-500"
                percentage={
                  summary?.total_emission
                    ? ((summary.food_emission / summary.total_emission) * 100).toFixed(0)
                    : 0
                }
              />
              <BreakdownItem
                label="Energy"
                value={summary?.energy_emission || 0}
                color="bg-purple-500"
                percentage={
                  summary?.total_emission
                    ? ((summary.energy_emission / summary.total_emission) * 100).toFixed(0)
                    : 0
                }
              />
            </div>
          </div>

          {/* Quick Actions */}
          <div className="bg-white p-6 rounded-xl shadow-md">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
            <div className="space-y-4">
              <Link
                href="/track"
                className="flex items-center p-4 bg-primary-50 rounded-lg hover:bg-primary-100 transition"
              >
                <span className="text-2xl mr-4">➕</span>
                <div>
                  <div className="font-medium text-gray-900">Log New Activity</div>
                  <div className="text-sm text-gray-600">Track your transport, food, or energy</div>
                </div>
              </Link>
              <button
                onClick={handleCheckIn}
                className="w-full flex items-center p-4 bg-amber-50 rounded-lg hover:bg-amber-100 transition"
              >
                <span className="text-2xl mr-4">🎯</span>
                <div className="text-left">
                  <div className="font-medium text-gray-900">Daily Check-in</div>
                  <div className="text-sm text-gray-600">+5 points for logging today</div>
                </div>
              </button>
              <Link
                href="/recommendations"
                className="flex items-center p-4 bg-green-50 rounded-lg hover:bg-green-100 transition"
              >
                <span className="text-2xl mr-4">💡</span>
                <div>
                  <div className="font-medium text-gray-900">View Recommendations</div>
                  <div className="text-sm text-gray-600">Get personalized tips to reduce</div>
                </div>
              </Link>
            </div>
          </div>
        </div>

        {/* Badges */}
        <div className="bg-white p-6 rounded-xl shadow-md">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Your Badges</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {stats?.badges.map((badge) => (
              <div
                key={badge.id}
                className={`p-4 rounded-lg text-center ${
                  badge.earned ? 'bg-primary-50' : 'bg-gray-50 opacity-50'
                }`}
              >
                <div className="text-3xl mb-2">{badge.icon}</div>
                <div className="text-sm font-medium text-gray-900">{badge.name}</div>
                <div className="text-xs text-gray-500 mt-1">{badge.description}</div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}

function BreakdownItem({
  label,
  value,
  color,
  percentage,
}: {
  label: string;
  value: number;
  color: string;
  percentage: string | number;
}) {
  return (
    <div>
      <div className="flex justify-between items-center mb-1">
        <span className="text-sm font-medium text-gray-700">{label}</span>
        <span className="text-sm text-gray-500">
          {value.toFixed(1)} kg ({percentage}%)
        </span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className={`${color} h-2 rounded-full`}
          style={{ width: `${percentage}%` }}
        ></div>
      </div>
    </div>
  );
}
