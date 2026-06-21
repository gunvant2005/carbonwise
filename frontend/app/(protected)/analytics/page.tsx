'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { emissionsAPI } from '@/lib/api';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

interface TrendData {
  date: string;
  emission: number;
}

interface BreakdownData {
  transport: number;
  food: number;
  energy: number;
}

const COLORS = ['#3b82f6', '#f59e0b', '#8b5cf6'];

export default function AnalyticsPage() {
  const [trends, setTrends] = useState<TrendData[]>([]);
  const [breakdown, setBreakdown] = useState<BreakdownData>({ transport: 0, food: 0, energy: 0 });
  const [loading, setLoading] = useState(true);
  const [days, setDays] = useState(7);

  useEffect(() => {
    fetchData();
  }, [days]);

  const fetchData = async () => {
    try {
      const [trendsRes, breakdownRes] = await Promise.all([
        emissionsAPI.getTrends(days),
        emissionsAPI.getBreakdown(),
      ]);
      setTrends(trendsRes.data);
      setBreakdown(breakdownRes.data);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const pieData = [
    { name: 'Transport', value: breakdown.transport },
    { name: 'Food', value: breakdown.food },
    { name: 'Energy', value: breakdown.energy },
  ].filter((d) => d.value > 0);

  const total = breakdown.transport + breakdown.food + breakdown.energy;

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
            <Link href="/dashboard" className="text-gray-600 hover:text-primary-600">
              Dashboard
            </Link>
            <Link href="/track" className="text-gray-600 hover:text-primary-600">
              Track
            </Link>
            <Link href="/history" className="text-gray-600 hover:text-primary-600">
              History
            </Link>
            <Link href="/analytics" className="text-primary-600 font-medium">
              Analytics
            </Link>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-8 flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
            <p className="text-gray-600">Visualize your carbon footprint trends</p>
          </div>
          <div className="flex items-center space-x-4">
            <span className="text-sm text-gray-600">Time range:</span>
            <select
              value={days}
              onChange={(e) => setDays(Number(e.target.value))}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            >
              <option value={7}>Last 7 days</option>
              <option value={14}>Last 14 days</option>
              <option value={30}>Last 30 days</option>
            </select>
          </div>
        </div>

        {loading ? (
          <div className="flex justify-center py-20">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary-500"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Emissions Trend */}
            <div className="bg-white p-6 rounded-xl shadow-md">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Emissions Trend</h2>
              {trends.length === 0 ? (
                <div className="h-64 flex items-center justify-center text-gray-500">
                  No data available. Start tracking to see your trends!
                </div>
              ) : (
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={trends}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis
                      dataKey="date"
                      stroke="#6b7280"
                      fontSize={12}
                      tickFormatter={(value) => {
                        const date = new Date(value);
                        return `${date.getMonth() + 1}/${date.getDate()}`;
                      }}
                    />
                    <YAxis stroke="#6b7280" fontSize={12} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#fff', border: '1px solid #e5e7eb', borderRadius: '8px' }}
                      formatter={(value: number) => [`${value.toFixed(2)} kg CO₂`, 'Emission']}
                    />
                    <Line
                      type="monotone"
                      dataKey="emission"
                      stroke="#10b981"
                      strokeWidth={2}
                      dot={{ fill: '#10b981', strokeWidth: 2 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </div>

            {/* Breakdown Pie Chart */}
            <div className="bg-white p-6 rounded-xl shadow-md">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Emissions Breakdown</h2>
              {total === 0 ? (
                <div className="h-64 flex items-center justify-center text-gray-500">
                  No data available. Start tracking to see your breakdown!
                </div>
              ) : (
                <>
                  <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                      <Pie
                        data={pieData}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={100}
                        paddingAngle={2}
                        dataKey="value"
                      >
                        {pieData.map((_, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip
                        formatter={(value: number) => [
                          `${value.toFixed(2)} kg CO₂ (${((value / total) * 100).toFixed(1)}%)`,
                          'Emission',
                        ]}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                  <div className="flex justify-center space-x-6 mt-4">
                    {pieData.map((entry, index) => (
                      <div key={entry.name} className="flex items-center">
                        <div
                          className="w-3 h-3 rounded-full mr-2"
                          style={{ backgroundColor: COLORS[index] }}
                        ></div>
                        <span className="text-sm text-gray-600">
                          {entry.name}: {entry.value.toFixed(1)} kg
                        </span>
                      </div>
                    ))}
                  </div>
                </>
              )}
            </div>

            {/* Summary Stats */}
            <div className="bg-white p-6 rounded-xl shadow-md lg:col-span-2">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Summary Statistics</h2>
              <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <div className="text-2xl mb-1">🚗</div>
                  <div className="text-sm text-gray-600">Transport</div>
                  <div className="text-xl font-bold text-blue-600">{breakdown.transport.toFixed(1)} kg</div>
                </div>
                <div className="text-center p-4 bg-amber-50 rounded-lg">
                  <div className="text-2xl mb-1">🍽️</div>
                  <div className="text-sm text-gray-600">Food</div>
                  <div className="text-xl font-bold text-amber-600">{breakdown.food.toFixed(1)} kg</div>
                </div>
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <div className="text-2xl mb-1">⚡</div>
                  <div className="text-sm text-gray-600">Energy</div>
                  <div className="text-xl font-bold text-purple-600">{breakdown.energy.toFixed(1)} kg</div>
                </div>
                <div className="text-center p-4 bg-primary-50 rounded-lg">
                  <div className="text-2xl mb-1">🌍</div>
                  <div className="text-sm text-gray-600">Total</div>
                  <div className="text-xl font-bold text-primary-600">{total.toFixed(1)} kg</div>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
