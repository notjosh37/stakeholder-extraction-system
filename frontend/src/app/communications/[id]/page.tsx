'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import api from '@/lib/api';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { Badge, SentimentBadge, SeverityBadge, StatusBadge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { LoadingPage } from '@/components/ui/LoadingSpinner';
import { DateDisplay } from '@/components/shared/DateDisplay';
import { ConfidenceIndicator, ConfidenceBadge } from '@/components/shared/ConfidenceIndicator';

interface Communication {
  id: number;
  subject: string;
  communication_type: string;
  communication_date: string;
  summary: string;
  key_points: string[];
  overall_sentiment: string;
  sentiment_confidence: number;
  concerns_level: string;
  requires_immediate_attention: boolean;
  contains_grievance: boolean;
  follow_up_required: boolean;
  overall_confidence: number;
  stakeholders: any[];
  issues: any[];
  commitments: any[];
  action_items: any[];
  document: {
    id: number;
    filename: string;
    file_type: string;
    upload_date: string;
  };
}

export default function CommunicationDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [communication, setCommunication] = useState<Communication | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchCommunication() {
      try {
        const data = await api.getCommunicationById(Number(params.id));
        setCommunication(data);
      } catch (err: any) {
        setError(err.message || 'Failed to load communication');
      } finally {
        setLoading(false);
      }
    }

    if (params.id) {
      fetchCommunication();
    }
  }, [params.id]);

  if (loading) return <LoadingPage />;

  if (error || !communication) {
    return (
      <div className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-4xl mx-auto">
          <Card>
            <CardContent>
              <div className="text-center py-12">
                <p className="text-red-600 text-lg">{error || 'Communication not found'}</p>
                <Button onClick={() => router.push('/communications')} className="mt-4">
                  Back to Communications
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
              href="/communications"
              className="text-blue-600 hover:text-blue-800 flex items-center gap-2 mb-2"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
              Back to Communications
            </Link>
            <h1 className="text-3xl font-bold text-gray-900">{communication.subject}</h1>
            <div className="flex items-center gap-3 mt-2">
              <Badge variant="info">{communication.communication_type.replace('_', ' ')}</Badge>
              <DateDisplay date={communication.communication_date} />
              <ConfidenceBadge confidence={communication.overall_confidence} />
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

        {/* Alert Flags */}
        {(communication.requires_immediate_attention || communication.contains_grievance || communication.follow_up_required) && (
          <Card className="border-l-4 border-red-500">
            <CardContent>
              <div className="flex items-start gap-3">
                <svg className="w-6 h-6 text-red-500 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
                <div>
                  <h3 className="font-semibold text-red-900">Attention Required</h3>
                  <ul className="mt-1 text-sm text-red-700 space-y-1">
                    {communication.requires_immediate_attention && <li>• Requires immediate attention</li>}
                    {communication.contains_grievance && <li>• Contains formal grievance</li>}
                    {communication.follow_up_required && <li>• Follow-up action required</li>}
                  </ul>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Main Info Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Summary */}
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>Summary</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-gray-700 whitespace-pre-wrap">{communication.summary}</p>

              {communication.key_points && communication.key_points.length > 0 && (
                <div className="mt-6">
                  <h4 className="font-semibold text-gray-900 mb-3">Key Points</h4>
                  <ul className="space-y-2">
                    {communication.key_points.map((point: string, idx: number) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="text-blue-600 mt-1">•</span>
                        <span className="text-gray-700">{point}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Metadata */}
          <Card>
            <CardHeader>
              <CardTitle>Details</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium text-gray-600">Sentiment</label>
                <div className="mt-1">
                  <SentimentBadge sentiment={communication.overall_sentiment} />
                  {communication.sentiment_confidence && (
                    <div className="mt-2">
                      <ConfidenceIndicator confidence={communication.sentiment_confidence} size="sm" />
                    </div>
                  )}
                </div>
              </div>

              {communication.concerns_level && (
                <div>
                  <label className="text-sm font-medium text-gray-600">Concern Level</label>
                  <div className="mt-1">
                    <Badge variant={communication.concerns_level === 'high' ? 'danger' : communication.concerns_level === 'medium' ? 'warning' : 'default'}>
                      {communication.concerns_level}
                    </Badge>
                  </div>
                </div>
              )}

              <div>
                <label className="text-sm font-medium text-gray-600">Source Document</label>
                <div className="mt-1">
                  <Link
                    href={`/documents/${communication.document.id}`}
                    className="text-blue-600 hover:text-blue-800 text-sm"
                  >
                    {communication.document.filename}
                  </Link>
                  <p className="text-xs text-gray-500 mt-1">
                    Uploaded: <DateDisplay date={communication.document.upload_date} showRelative />
                  </p>
                </div>
              </div>

              <div>
                <label className="text-sm font-medium text-gray-600">Overall Confidence</label>
                <div className="mt-2">
                  <ConfidenceIndicator confidence={communication.overall_confidence} />
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Stakeholders */}
        {communication.stakeholders && communication.stakeholders.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Stakeholders ({communication.stakeholders.length})</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {communication.stakeholders.map((stakeholder: any) => (
                  <Link
                    key={stakeholder.id}
                    href={`/stakeholders/${stakeholder.id}`}
                    className="border border-gray-200 rounded-lg p-4 hover:border-blue-500 hover:shadow-md transition-all"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h4 className="font-semibold text-gray-900">{stakeholder.name}</h4>
                        {stakeholder.organization && (
                          <p className="text-sm text-gray-600">{stakeholder.organization}</p>
                        )}
                        {stakeholder.role && (
                          <p className="text-sm text-gray-500">{stakeholder.role}</p>
                        )}
                      </div>
                      <Badge variant="secondary">{stakeholder.type}</Badge>
                    </div>
                    {stakeholder.role_in_communication && (
                      <p className="text-sm text-gray-600 mt-2 italic">Role: {stakeholder.role_in_communication}</p>
                    )}
                  </Link>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Issues */}
        {communication.issues && communication.issues.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Issues & Concerns ({communication.issues.length})</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {communication.issues.map((issue: any) => (
                  <div key={issue.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <Badge variant="info">{issue.category}</Badge>
                        {issue.severity && <SeverityBadge severity={issue.severity} />}
                        <StatusBadge status={issue.status} />
                      </div>
                      <ConfidenceBadge confidence={issue.confidence} />
                    </div>
                    <p className="text-gray-700">{issue.description}</p>
                    {issue.affected_location && (
                      <p className="text-sm text-gray-600 mt-2">
                        <span className="font-medium">Location:</span> {issue.affected_location}
                      </p>
                    )}
                    {issue.supporting_evidence && (
                      <p className="text-sm text-gray-600 mt-1">
                        <span className="font-medium">Evidence:</span> {issue.supporting_evidence}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Commitments */}
        {communication.commitments && communication.commitments.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Commitments ({communication.commitments.length})</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {communication.commitments.map((commitment: any) => (
                  <div key={commitment.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-start justify-between mb-2">
                      <StatusBadge status={commitment.status} />
                      <ConfidenceBadge confidence={commitment.confidence} />
                    </div>
                    <p className="text-gray-700 font-medium">{commitment.description}</p>
                    <div className="grid grid-cols-2 gap-4 mt-3 text-sm">
                      <div>
                        <span className="font-medium text-gray-600">Responsible:</span>
                        <p className="text-gray-900">{commitment.responsible_party}</p>
                      </div>
                      {commitment.deadline && (
                        <div>
                          <span className="font-medium text-gray-600">Deadline:</span>
                          <p className="text-gray-900">
                            <DateDisplay date={commitment.deadline} />
                          </p>
                        </div>
                      )}
                    </div>
                    {commitment.verification_method && (
                      <p className="text-sm text-gray-600 mt-2">
                        <span className="font-medium">Verification:</span> {commitment.verification_method}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Action Items */}
        {communication.action_items && communication.action_items.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Action Items ({communication.action_items.length})</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {communication.action_items.map((item: any) => (
                  <div key={item.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <StatusBadge status={item.status} />
                        {item.priority && (
                          <Badge variant={item.priority === 'high' ? 'danger' : item.priority === 'medium' ? 'warning' : 'default'}>
                            {item.priority}
                          </Badge>
                        )}
                      </div>
                      <ConfidenceBadge confidence={item.confidence} />
                    </div>
                    <p className="text-gray-700">{item.description}</p>
                    <div className="grid grid-cols-2 gap-4 mt-3 text-sm">
                      {item.assignee && (
                        <div>
                          <span className="font-medium text-gray-600">Assigned to:</span>
                          <p className="text-gray-900">{item.assignee}</p>
                        </div>
                      )}
                      {item.deadline && (
                        <div>
                          <span className="font-medium text-gray-600">Deadline:</span>
                          <p className="text-gray-900">
                            <DateDisplay date={item.deadline} />
                          </p>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
