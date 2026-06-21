'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { activitiesAPI } from '@/lib/api';

const ACTIVITY_TYPES = [
  {
    type: 'transport',
    label: 'Transport',
    icon: '🚗',
    subtypes: [
      { value: 'car_petrol', label: 'Car (Petrol)' },
      { value: 'car_diesel', label: 'Car (Diesel)' },
      { value: 'car_electric', label: 'Car (Electric)' },
      { value: 'motorcycle', label: 'Motorcycle' },
      { value: 'bus', label: 'Bus' },
      { value: 'train', label: 'Train' },
      { value: 'flight_short', label: 'Flight (Short-haul)' },
      { value: 'flight_long', label: 'Flight (Long-haul)' },
    ],
    defaultUnit: 'km',
  },
  {
    type: 'food',
    label: 'Food',
    icon: '🍽️',
    subtypes: [
      { value: 'vegan', label: 'Vegan' },
      { value: 'vegetarian', label: 'Vegetarian' },
      { value: 'pescatarian', label: 'Pescatarian' },
      { value: 'omnivore', label: 'Omnivore' },
      { value: 'beef', label: 'Beef' },
      { value: 'chicken', label: 'Chicken' },
    ],
    defaultUnit: 'day',
  },
  {
    type: 'energy',
    label: 'Energy',
    icon: '⚡',
    subtypes: [
      { value: 'electricity', label: 'Electricity' },
      { value: 'natural_gas', label: 'Natural Gas' },
      { value: 'lpg', label: 'LPG' },
      { value: 'solar', label: 'Solar' },
    ],
    defaultUnit: 'kWh',
  },
];

export default function TrackPage() {
  const [selectedType, setSelectedType] = useState('transport');
  const [subtype, setSubtype] = useState('');
  const [value, setValue] = useState('');
  const [unit, setUnit] = useState('km');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);
  const router = useRouter();

  const currentType = ACTIVITY_TYPES.find((t) => t.type === selectedType)!;

  const handleTypeChange = (type: string) => {
    setSelectedType(type);
    const typeConfig = ACTIVITY_TYPES.find((t) => t.type === type)!;
    setSubtype(typeConfig.subtypes[0].value);
    setUnit(typeConfig.defaultUnit);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setMessage(null);

    try {
      await activitiesAPI.create({
        type: selectedType,
        subtype,
        value: parseFloat(value),
        unit,
      });
      setMessage({ type: 'success', text: 'Activity logged successfully!' });
      setValue('');
      setTimeout(() => {
        router.push('/dashboard');
      }, 1500);
    } catch (error: any) {
      setMessage({
        type: 'error',
        text: error.response?.data?.detail || 'Failed to log activity',
      });
    } finally {
      setLoading(false);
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
            <Link href="/track" className="text-primary-600 font-medium">
              Track
            </Link>
            <Link href="/analytics" className="text-gray-600 hover:text-primary-600">
              Analytics
            </Link>
            <Link href="/recommendations" className="text-gray-600 hover:text-primary-600">
              Recommendations
            </Link>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-2xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-gray-900">Log Activity</h1>
          <p className="text-gray-600">Track your carbon footprint</p>
        </div>

        <div className="bg-white p-6 rounded-xl shadow-md">
          {message && (
            <div
              className={`mb-6 p-4 rounded-lg ${
                message.type === 'success'
                  ? 'bg-green-50 text-green-700 border border-green-200'
                  : 'bg-red-50 text-red-700 border border-red-200'
              }`}
            >
              {message.text}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Activity Type */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-3">
                Activity Type
              </label>
              <div className="grid grid-cols-3 gap-4">
                {ACTIVITY_TYPES.map((type) => (
                  <button
                    key={type.type}
                    type="button"
                    onClick={() => handleTypeChange(type.type)}
                    className={`p-4 rounded-lg border-2 transition ${
                      selectedType === type.type
                        ? 'border-primary-500 bg-primary-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                  >
                    <span className="text-2xl block mb-1">{type.icon}</span>
                    <span className="text-sm font-medium">{type.label}</span>
                  </button>
                ))}
              </div>
            </div>

            {/* Subtype */}
            <div>
              <label htmlFor="subtype" className="block text-sm font-medium text-gray-700 mb-1">
                {currentType.label} Type
              </label>
              <select
                id="subtype"
                value={subtype}
                onChange={(e) => setSubtype(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              >
                {currentType.subtypes.map((s) => (
                  <option key={s.value} value={s.value}>
                    {s.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Value and Unit */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label htmlFor="value" className="block text-sm font-medium text-gray-700 mb-1">
                  Value
                </label>
                <input
                  type="number"
                  id="value"
                  value={value}
                  onChange={(e) => setValue(e.target.value)}
                  step="0.01"
                  min="0"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                  placeholder="Enter value"
                  required
                />
              </div>
              <div>
                <label htmlFor="unit" className="block text-sm font-medium text-gray-700 mb-1">
                  Unit
                </label>
                <select
                  id="unit"
                  value={unit}
                  onChange={(e) => setUnit(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  {selectedType === 'transport' && (
                    <>
                      <option value="km">Kilometers (km)</option>
                      <option value="miles">Miles</option>
                    </>
                  )}
                  {selectedType === 'food' && (
                    <>
                      <option value="day">Day(s)</option>
                      <option value="meal">Meal(s)</option>
                    </>
                  )}
                  {selectedType === 'energy' && (
                    <>
                      <option value="kWh">kWh</option>
                      <option value="unit">Unit(s)</option>
                    </>
                  )}
                </select>
              </div>
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={loading}
              className="w-full py-3 bg-primary-500 text-white font-semibold rounded-lg hover:bg-primary-600 transition disabled:opacity-50"
            >
              {loading ? 'Logging...' : 'Log Activity'}
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}
