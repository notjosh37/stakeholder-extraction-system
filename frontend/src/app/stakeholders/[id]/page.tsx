'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import api from '@/lib/api';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { LoadingPage } from '@/components/ui/LoadingSpinner';
import { DateDisplay } from '@/components/shared/DateDisplay';

interface Stakeholder {
  id: number;
  name: string;
  type: string;
  organization: string | null;
  role: string | null;
  email: string | null;
  phone: string | null;
  location: string | null;
}

interface Communication {
  id: number;
  subject: string;
  communication_type: string;
  communication_date: string;
  overall_sentiment: string;
  requires_immediate_attention: boolean;
}

export default function StakeholderDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [stakeholder, setStakeholder] = useState<Stakeholder | null>(null);
  const [communications, setCommunications] = useState<Communication[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchData() {
      try {
        const [stakeholderData, commsData] = await Promise.all([
          api.getStakeholderById(Number(params.id)),
          api.getStakeholderCommunications(Number(params.id)),
        ]);
        setStakeholder(stakeholderData);
        setCommunications(commsData);
      } catch (err: any) {
        setError(err.message || 'Failed to load stakeholder');
      } finally {
        setLoading(false);
      }
    }

    if (params.id) {
      fetchData();
    }
  }, [params.id]);

  if (loading) return <LoadingPage />;

  if (error || !stakeholder) {
    return (
      <div className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-4xl mx-auto">
          <Card>
            <CardContent>
              <div className="text-center py-12">
                <p className="text-red-600 text-lg">{error || 'Stakeholder not found'}</p>
                <Button onClick={() => router.push('/stakeholders')} className="mt-4">
                  Back to Stakeholders
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-6xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <Link
              href="/stakeholders"
              className="text-blue-600 hover:text-blue-800 flex items-center gap-2 mb-2"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
              Back to Stakeholders
            </Link>
            <h1 className="text-3xl font-bold text-gray-900">{stakeholder.name}</h1>
            <div className="flex items-center gap-3 mt-2">
              <Badge variant="secondary">{stakeholder.type}</Badge>
            </div>
          </div>
          <div className="flex gap-2">
            <Button variant="secondary" size="sm">
              Edit
            </Button>
            <Button variant="secondary" size="sm">
              Export
            </Button>
          </div>
        </div>

        {/* Main Info Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Contact Information */}
          <Card className="lg:col-span-1">
            <CardHeader>
              <CardTitle>Contact Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {stakeholder.organization && (
                <div>
                  <label className="text-sm font-medium text-gray-600">Organization</label>
                  <p className="text-gray-900 mt-1">{stakeholder.organization}</p>
                </div>
              )}

              {stakeholder.role && (
                <div>
                  <label className="text-sm font-medium text-gray-600">Role</label>
                  <p className="text-gray-900 mt-1">{stakeholder.role}</p>
                </div>
              )}

              {stakeholder.email && (
                <div>
                  <label className="text-sm font-medium text-gray-600">Email</label>
                  <a
                    href={`mailto:${stakeholder.email}`}
                    className="text-blue-600 hover:text-blue-800 block mt-1"
                  >
                    {stakeholder.email}
                  </a>
                </div>
              )}

              {stakeholder.phone && (
                <div>
                  <label className="text-sm font-medium text-gray-600">Phone</label>
                  <a
                    href={`tel:${stakeholder.phone}`}
                    className="text-blue-600 hover:text-blue-800 block mt-1"
                  >
                    {stakeholder.phone}
                  </a>
                </div>
              )}

              {stakeholder.location && (
                <div>
                  <label className="text-sm font-medium text-gray-600">Location</label>
                  <p className="text-gray-900 mt-1 flex items-start gap-2">
                    <svg className="w-5 h-5 text-gray-400 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                    </svg>
                    {stakeholder.location}
                  </p>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Statistics */}
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>Engagement Statistics</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-blue-50 rounded-lg p-4">
                  <p className="text-sm text-blue-600 font-medium">Total Communications</p>
                  <p className="text-2xl font-bold text-blue-900 mt-1">{communications.length}</p>
                </div>
                <div className="bg-yellow-50 rounded-lg p-4">
                  <p className="text-sm text-yellow-600 font-medium">Requires Attention</p>
                  <p className="text-2xl font-bold text-yellow-900 mt-1">
                    {communications.filter((c) => c.requires_immediate_attention).length}
                  </p>
                </div>
                <div className="bg-green-50 rounded-lg p-4">
                  <p className="text-sm text-green-600 font-medium">Positive</p>
                  <p className="text-2xl font-bold text-green-900 mt-1">
                    {communications.filter((c) => c.overall_sentiment === 'positive' || c.overall_sentiment === 'supportive').length}
                  </p>
                </div>
                <div className="bg-red-50 rounded-lg p-4">
                  <p className="text-sm text-red-600 font-medium">Negative</p>
                  <p className="text-2xl font-bold text-red-900 mt-1">
                    {communications.filter((c) => c.overall_sentiment === 'negative' || c.overall_sentiment === 'concerned' || c.overall_sentiment === 'angry').length}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Communications Timeline */}
        <Card>
          <CardHeader>
            <CardTitle>Communication History ({communications.length})</CardTitle>
          </CardHeader>
          <CardContent>
            {communications.length === 0 ? (
              <div className="text-center py-12">
                <p className="text-gray-500">No communications found</p>
              </div>
            ) : (
              <div className="space-y-4">
                {communications
                  .sort((a, b) => new Date(b.communication_date).getTime() - new Date(a.communication_date).getTime())
                  .map((comm) => (
                    <Link
                      key={comm.id}
                      href={`/communications/${comm.id}`}
                      className="block border border-gray-200 rounded-lg p-4 hover:border-blue-500 hover:shadow-md transition-all"
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-3 mb-2">
                            <DateDisplay date={comm.communication_date} />
                            <Badge variant="info">{comm.communication_type.replace('_', ' ')}</Badge>
                            {comm.requires_immediate_attention && (
                              <Badge variant="danger">Urgent</Badge>
                            )}
                          </div>
                          <h4 className="font-semibold text-gray-900">{comm.subject}</h4>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge
                            variant={
                              comm.overall_sentiment === 'positive' || comm.overall_sentiment === 'supportive'
                                ? 'success'
                                : comm.overall_sentiment === 'negative' || comm.overall_sentiment === 'angry'
                                ? 'danger'
                                : comm.overall_sentiment === 'concerned'
                                ? 'warning'
                                : 'default'
                            }
                          >
                            {comm.overall_sentiment}
                          </Badge>
                          <svg className="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                          </svg>
                        </div>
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
