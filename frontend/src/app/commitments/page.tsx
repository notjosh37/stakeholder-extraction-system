'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import api from '@/lib/api';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/Card';
import { StatusBadge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Modal } from '@/components/ui/Modal';
import { LoadingPage } from '@/components/ui/LoadingSpinner';
import { DateDisplay } from '@/components/shared/DateDisplay';
import { ConfidenceBadge } from '@/components/shared/ConfidenceIndicator';

interface Commitment {
  id: number;
  communication_id: number;
  description: string;
  responsible_party: string;
  deadline: string | null;
  deadline_text: string | null;
  verification_method: string | null;
  status: string;
  confidence: number;
  communication?: {
    subject: string;
  };
}

export default function CommitmentsPage() {
  const [commitments, setCommitments] = useState<Commitment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filterStatus, setFilterStatus] = useState<string>('all');
  const [selectedCommitment, setSelectedCommitment] = useState<Commitment | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [updatingStatus, setUpdatingStatus] = useState(false);

  const statusOptions = ['all', 'pending', 'in_progress', 'completed', 'overdue', 'cancelled'];

  useEffect(() => {
    fetchCommitments();
  }, [filterStatus]);

  async function fetchCommitments() {
    try {
      const params: any = {};
      if (filterStatus !== 'all') {
        params.status = filterStatus;
      }
      const data = await api.getCommitments(params);
      setCommitments(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load commitments');
    } finally {
      setLoading(false);
    }
  }

  async function handleStatusUpdate(commitmentId: number, newStatus: string) {
    setUpdatingStatus(true);
    try {
      await api.updateCommitmentStatus(commitmentId, newStatus);
      await fetchCommitments();
      setIsModalOpen(false);
      setSelectedCommitment(null);
    } catch (err: any) {
      alert(err.message || 'Failed to update status');
    } finally {
      setUpdatingStatus(false);
    }
  }

  function getStatusColor(status: string): string {
    switch (status) {
      case 'overdue':
        return 'border-l-red-500';
      case 'in_progress':
        return 'border-l-blue-500';
      case 'completed':
        return 'border-l-green-500';
      case 'pending':
        return 'border-l-yellow-500';
      default:
        return 'border-l-gray-300';
    }
  }

  function isOverdue(deadline: string | null): boolean {
    if (!deadline) return false;
    return new Date(deadline) < new Date();
  }

  if (loading) return <LoadingPage />;

  const stats = {
    total: commitments.length,
    pending: commitments.filter((c) => c.status === 'pending').length,
    in_progress: commitments.filter((c) => c.status === 'in_progress').length,
    completed: commitments.filter((c) => c.status === 'completed').length,
    overdue: commitments.filter((c) => c.deadline && isOverdue(c.deadline) && c.status !== 'completed').length,
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Commitments Dashboard</h1>
            <p className="text-gray-600 mt-1">Track and manage all stakeholder commitments</p>
          </div>
          <Button variant="secondary">
            <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            Export Report
          </Button>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-700">{error}</p>
          </div>
        )}

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-6">
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-gray-600">Total</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">{stats.total}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-yellow-600">Pending</p>
              <p className="text-3xl font-bold text-yellow-900 mt-1">{stats.pending}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-blue-600">In Progress</p>
              <p className="text-3xl font-bold text-blue-900 mt-1">{stats.in_progress}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-green-600">Completed</p>
              <p className="text-3xl font-bold text-green-900 mt-1">{stats.completed}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="pt-6">
              <p className="text-sm text-red-600">Overdue</p>
              <p className="text-3xl font-bold text-red-900 mt-1">{stats.overdue}</p>
            </CardContent>
          </Card>
        </div>

        {/* Filter */}
        <Card className="mb-6">
          <CardContent>
            <div className="flex items-center gap-4">
              <label className="text-sm font-medium text-gray-700">Filter by Status:</label>
              <div className="flex gap-2">
                {statusOptions.map((status) => (
                  <button
                    key={status}
                    onClick={() => setFilterStatus(status)}
                    className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                      filterStatus === status
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {status.charAt(0).toUpperCase() + status.slice(1).replace('_', ' ')}
                  </button>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Commitments List */}
        <Card>
          <CardHeader>
            <CardTitle>Commitments ({commitments.length})</CardTitle>
          </CardHeader>
          <CardContent>
            {commitments.length === 0 ? (
              <div className="text-center py-12">
                <p className="text-gray-500">No commitments found</p>
              </div>
            ) : (
              <div className="space-y-4">
                {commitments
                  .sort((a, b) => {
                    if (!a.deadline) return 1;
                    if (!b.deadline) return -1;
                    return new Date(a.deadline).getTime() - new Date(b.deadline).getTime();
                  })
                  .map((commitment) => (
                    <div
                      key={commitment.id}
                      className={`border border-gray-200 border-l-4 ${getStatusColor(commitment.status)} rounded-lg p-4 hover:shadow-md transition-all`}
                    >
                      <div className="flex items-start justify-between mb-3">
                        <div className="flex items-center gap-2">
                          <StatusBadge status={commitment.status} />
                          {commitment.deadline && isOverdue(commitment.deadline) && commitment.status !== 'completed' && (
                            <span className="px-2 py-1 bg-red-100 text-red-800 text-xs font-medium rounded">
                              OVERDUE
                            </span>
                          )}
                        </div>
                        <div className="flex items-center gap-2">
                          <ConfidenceBadge confidence={commitment.confidence} />
                          <Button
                            size="sm"
                            variant="secondary"
                            onClick={() => {
                              setSelectedCommitment(commitment);
                              setIsModalOpen(true);
                            }}
                          >
                            Update Status
                          </Button>
                        </div>
                      </div>

                      <p className="text-gray-900 font-medium mb-3">{commitment.description}</p>

                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                        <div>
                          <span className="text-gray-600 font-medium">Responsible:</span>
                          <p className="text-gray-900">{commitment.responsible_party}</p>
                        </div>

                        {commitment.deadline && (
                          <div>
                            <span className="text-gray-600 font-medium">Deadline:</span>
                            <p className={`${isOverdue(commitment.deadline) && commitment.status !== 'completed' ? 'text-red-600 font-semibold' : 'text-gray-900'}`}>
                              <DateDisplay date={commitment.deadline} />
                            </p>
                          </div>
                        )}

                        {commitment.communication && (
                          <div className="md:col-span-2">
                            <span className="text-gray-600 font-medium">From:</span>
                            <Link
                              href={`/communications/${commitment.communication_id}`}
                              className="text-blue-600 hover:text-blue-800 block truncate"
                            >
                              {commitment.communication.subject}
                            </Link>
                          </div>
                        )}
                      </div>

                      {commitment.verification_method && (
                        <p className="text-sm text-gray-600 mt-3">
                          <span className="font-medium">Verification:</span> {commitment.verification_method}
                        </p>
                      )}
                    </div>
                  ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Status Update Modal */}
        {selectedCommitment && (
          <Modal
            isOpen={isModalOpen}
            onClose={() => {
              setIsModalOpen(false);
              setSelectedCommitment(null);
            }}
            title="Update Commitment Status"
            footer={
              <>
                <Button
                  variant="ghost"
                  onClick={() => {
                    setIsModalOpen(false);
                    setSelectedCommitment(null);
                  }}
                  disabled={updatingStatus}
                >
                  Cancel
                </Button>
              </>
            }
          >
            <div className="space-y-4">
              <p className="text-gray-700">{selectedCommitment.description}</p>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">Select New Status</label>
                <div className="grid grid-cols-2 gap-2">
                  {['pending', 'in_progress', 'completed', 'overdue', 'cancelled'].map((status) => (
                    <Button
                      key={status}
                      variant={selectedCommitment.status === status ? 'primary' : 'secondary'}
                      onClick={() => handleStatusUpdate(selectedCommitment.id, status)}
                      isLoading={updatingStatus}
                      className="w-full"
                    >
                      {status.charAt(0).toUpperCase() + status.slice(1).replace('_', ' ')}
                    </Button>
                  ))}
                </div>
              </div>
            </div>
          </Modal>
        )}
      </div>
    </div>
  );
}
