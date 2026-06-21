'use client';

import Link from 'next/link';
import { useAuth } from '@/lib/auth';

export default function HomePage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-gradient-to-b from-primary-50 to-white">
      {/* Header */}
      <header className="px-6 py-4 flex justify-between items-center max-w-7xl mx-auto">
        <div className="flex items-center space-x-2">
          <div className="w-8 h-8 bg-primary-500 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-xl">C</span>
          </div>
          <span className="text-xl font-bold text-primary-700">CarbonTrace</span>
        </div>
        <nav>
          {user ? (
            <Link
              href="/dashboard"
              className="px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition"
            >
              Dashboard
            </Link>
          ) : (
            <div className="space-x-4">
              <Link href="/login" className="text-gray-600 hover:text-primary-600">
                Login
              </Link>
              <Link
                href="/register"
                className="px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition"
              >
                Get Started
              </Link>
            </div>
          )}
        </nav>
      </header>

      {/* Hero Section */}
      <main className="max-w-7xl mx-auto px-6 py-16">
        <div className="text-center py-20">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            Track Your
            <span className="text-primary-500"> Carbon Footprint</span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
            Understand, track, and reduce your environmental impact with personalized insights
            and actionable recommendations.
          </p>
          <div className="flex justify-center gap-4">
            {user ? (
              <Link
                href="/dashboard"
                className="px-8 py-4 bg-primary-500 text-white text-lg rounded-xl hover:bg-primary-600 transition shadow-lg"
              >
                Go to Dashboard
              </Link>
            ) : (
              <Link
                href="/register"
                className="px-8 py-4 bg-primary-500 text-white text-lg rounded-xl hover:bg-primary-600 transition shadow-lg"
              >
                Start Tracking Free
              </Link>
            )}
            <Link
              href="#features"
              className="px-8 py-4 bg-white text-primary-600 border-2 border-primary-500 text-lg rounded-xl hover:bg-primary-50 transition"
            >
              Learn More
            </Link>
          </div>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 py-16">
          <div className="bg-white p-8 rounded-2xl shadow-md text-center">
            <div className="text-4xl font-bold text-primary-500 mb-2">100+</div>
            <div className="text-gray-600">Active Users</div>
          </div>
          <div className="bg-white p-8 rounded-2xl shadow-md text-center">
            <div className="text-4xl font-bold text-primary-500 mb-2">50k</div>
            <div className="text-gray-600">kg CO₂ Tracked</div>
          </div>
          <div className="bg-white p-8 rounded-2xl shadow-md text-center">
            <div className="text-4xl font-bold text-primary-500 mb-2">30%</div>
            <div className="text-gray-600">Avg. Reduction</div>
          </div>
        </div>

        {/* Features */}
        <section id="features" className="py-16">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Everything You Need to Go Green
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <FeatureCard
              icon="🚗"
              title="Transport Tracking"
              description="Log your daily commutes and see how different transport modes affect your carbon footprint."
            />
            <FeatureCard
              icon="🍽️"
              title="Food Habits"
              description="Track your dietary choices and discover how food choices impact the environment."
            />
            <FeatureCard
              icon="⚡"
              title="Energy Usage"
              description="Monitor your home energy consumption and find ways to reduce your energy bill."
            />
            <FeatureCard
              icon="📊"
              title="Analytics Dashboard"
              description="Visualize your emissions with beautiful charts and track your progress over time."
            />
            <FeatureCard
              icon="🎯"
              title="Smart Recommendations"
              description="Get personalized suggestions to reduce your carbon footprint based on your habits."
            />
            <FeatureCard
              icon="🏆"
              title="Gamification"
              description="Earn badges, maintain streaks, and compete with friends as you reduce your impact."
            />
          </div>
        </section>

        {/* CTA */}
        <section className="py-16 text-center">
          <div className="bg-primary-500 rounded-3xl p-12 text-white">
            <h2 className="text-3xl font-bold mb-4">Ready to Make a Difference?</h2>
            <p className="text-xl mb-8 text-primary-100">
              Join thousands of people working to reduce their carbon footprint.
            </p>
            <Link
              href="/register"
              className="inline-block px-8 py-4 bg-white text-primary-600 text-lg font-semibold rounded-xl hover:bg-primary-50 transition"
            >
              Get Started Now
            </Link>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="py-8 text-center text-gray-500">
        <p>© 2026 CarbonTrace. All rights reserved.</p>
      </footer>
    </div>
  );
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: string;
  title: string;
  description: string;
}) {
  return (
    <div className="bg-white p-8 rounded-2xl shadow-md hover:shadow-lg transition">
      <div className="text-4xl mb-4">{icon}</div>
      <h3 className="text-xl font-semibold text-gray-900 mb-2">{title}</h3>
      <p className="text-gray-600">{description}</p>
    </div>
  );
}
