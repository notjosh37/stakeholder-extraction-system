'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import api from '@/lib/api';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { LoadingPage } from '@/components/ui/LoadingSpinner';

interface Stakeholder {
  id: number;
  name: string;
  type: string;
  organization: string | null;
  role: string | null;
  email: string | null;
  phone: string | null;
  location: string | null;
  communications_count?: number;
}

export default function StakeholdersPage() {
  const [stakeholders, setStakeholders] = useState<Stakeholder[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState<string>('all');

  const stakeholderTypes = ['all', 'community', 'indigenous', 'ngo', 'government', 'industry', 'academic', 'media', 'other'];

  useEffect(() => {
    async function fetchStakeholders() {
      try {
        const params: any = {};
        if (filterType !== 'all') {
          params.type = filterType;
        }
        const data = await api.getStakeholders(params);
        setStakeholders(data);
      } catch (err: any) {
        setError(err.message || 'Failed to load stakeholders');
      } finally {
        setLoading(false);
      }
    }

    fetchStakeholders();
  }, [filterType]);

  const filteredStakeholders = stakeholders.filter((s) =>
    s.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (s.organization && s.organization.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  if (loading) return <LoadingPage />;

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Stakeholders</h1>
            <p className="text-gray-600 mt-1">Manage and track all stakeholder relationships</p>
          </div>
          <Button variant="primary">
            <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            Add Stakeholder
          </Button>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-700">{error}</p>
          </div>
        )}

        {/* Filters */}
        <Card className="mb-6">
          <CardContent>
            <div className="flex flex-col md:flex-row gap-4">
              <div className="flex-1">
                <label className="block text-sm font-medium text-gray-700 mb-2">Search</label>
                <input
                  type="text"
                  placeholder="Search by name or organization..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
                />
              </div>
              <div className="w-full md:w-64">
                <label className="block text-sm font-medium text-gray-700 mb-2">Type</label>
                <select
                  value={filterType}
                  onChange={(e) => setFilterType(e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-blue-500 focus:border-blue-500"
                >
                  {stakeholderTypes.map((type) => (
                    <option key={type} value={type}>
                      {type === 'all' ? 'All Types' : type.charAt(0).toUpperCase() + type.slice(1)}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Total Stakeholders</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">{stakeholders.length}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Community</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">
                {stakeholders.filter((s) => s.type === 'community').length}
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Indigenous</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">
                {stakeholders.filter((s) => s.type === 'indigenous').length}
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">NGO</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">
                {stakeholders.filter((s) => s.type === 'ngo').length}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Stakeholders Grid */}
        <Card>
          <CardHeader>
            <CardTitle>
              All Stakeholders ({filteredStakeholders.length})
            </CardTitle>
          </CardHeader>
          <CardContent>
            {filteredStakeholders.length === 0 ? (
              <div className="text-center py-12">
                <p className="text-gray-500">No stakeholders found</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {filteredStakeholders.map((stakeholder) => (
                  <Link
                    key={stakeholder.id}
                    href={`/stakeholders/${stakeholder.id}`}
                    className="border border-gray-200 rounded-lg p-4 hover:border-blue-500 hover:shadow-md transition-all"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <h3 className="font-semibold text-gray-900">{stakeholder.name}</h3>
                      <Badge variant="secondary">{stakeholder.type}</Badge>
                    </div>

                    {stakeholder.organization && (
                      <p className="text-sm text-gray-600 mb-1">{stakeholder.organization}</p>
                    )}

                    {stakeholder.role && (
                      <p className="text-sm text-gray-500 mb-3">{stakeholder.role}</p>
                    )}

                    {stakeholder.location && (
                      <p className="text-sm text-gray-500 flex items-center gap-1 mb-2">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                        </svg>
                        {stakeholder.location}
                      </p>
                    )}

                    <div className="flex items-center gap-4 mt-3 text-xs text-gray-500">
                      {stakeholder.email && (
                        <span className="flex items-center gap-1">
                          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                          </svg>
                          Email
                        </span>
                      )}
                      {stakeholder.phone && (
                        <span className="flex items-center gap-1">
                          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                          </svg>
                          Phone
                        </span>
                      )}
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
