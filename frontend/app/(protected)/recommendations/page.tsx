'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { recommendationsAPI } from '@/lib/api';

interface Recommendation {
  id: string;
  title: string;
  description: string;
  potential_savings: number;
  category: string;
  action_items: string[];
}

export default function RecommendationsPage() {
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchRecommendations();
  }, []);

  const fetchRecommendations = async () => {
    try {
      const response = await recommendationsAPI.getAll();
      setRecommendations(response.data);
    } catch (error) {
      console.error('Failed to fetch recommendations:', error);
    } finally {
      setLoading(false);
    }
  };

  const getCategoryColor = (category: string) => {
    switch (category) {
      case 'transport':
        return 'bg-blue-100 text-blue-700';
      case 'food':
        return 'bg-amber-100 text-amber-700';
      case 'energy':
        return 'bg-purple-100 text-purple-700';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'transport':
        return '🚗';
      case 'food':
        return '🍽️';
      case 'energy':
        return '⚡';
      default:
        return '💡';
    }
  };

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
            <Link href="/recommendations" className="text-primary-600 font-medium">
              Recommendations
            </Link>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-gray-900">Recommendations</h1>
          <p className="text-gray-600">Personalized suggestions to reduce your carbon footprint</p>
        </div>

        {/* Info Banner */}
        <div className="bg-primary-50 border border-primary-200 rounded-xl p-6 mb-8">
          <div className="flex items-start">
            <span className="text-3xl mr-4">💡</span>
            <div>
              <h2 className="text-lg font-semibold text-primary-800 mb-2">How recommendations work</h2>
              <p className="text-primary-700">
                Based on your activity history, we analyze your carbon footprint patterns and provide
                personalized suggestions. Each recommendation shows potential savings you could achieve
                by making small changes to your daily habits.
              </p>
            </div>
          </div>
        </div>

        {loading ? (
          <div className="flex justify-center py-20">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary-500"></div>
          </div>
        ) : recommendations.length === 0 ? (
          <div className="bg-white rounded-xl shadow-md p-12 text-center">
            <span className="text-6xl mb-4 block">📊</span>
            <h2 className="text-xl font-semibold text-gray-900 mb-2">No Recommendations Yet</h2>
            <p className="text-gray-600 mb-6">
              Start tracking your activities to receive personalized recommendations!
            </p>
            <Link
              href="/track"
              className="inline-block px-6 py-3 bg-primary-500 text-white font-semibold rounded-lg hover:bg-primary-600 transition"
            >
              Log Your First Activity
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {recommendations.map((rec) => (
              <div key={rec.id} className="bg-white p-6 rounded-xl shadow-md">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center">
                    <span className="text-3xl mr-3">{getCategoryIcon(rec.category)}</span>
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">{rec.title}</h3>
                      <span className={`text-xs px-2 py-1 rounded-full ${getCategoryColor(rec.category)}`}>
                        {rec.category}
                      </span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-primary-500">
                      {rec.potential_savings * 100}%
                    </div>
                    <div className="text-xs text-gray-500">potential savings</div>
                  </div>
                </div>

                <p className="text-gray-600 mb-4">{rec.description}</p>

                <div className="border-t pt-4">
                  <h4 className="text-sm font-medium text-gray-700 mb-2">Action items:</h4>
                  <ul className="space-y-2">
                    {rec.action_items.map((item, index) => (
                      <li key={index} className="flex items-start">
                        <span className="text-primary-500 mr-2">✓</span>
                        <span className="text-sm text-gray-600">{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
