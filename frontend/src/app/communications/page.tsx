'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { communicationAPI } from '@/lib/api'
import { format } from 'date-fns'

interface Communication {
  id: number
  subject: string | null
  communication_type: string
  communication_date: string | null
  overall_sentiment: string | null
  requires_immediate_attention: boolean
  contains_grievance: boolean
  num_issues: number
  num_commitments: number
}

export default function CommunicationsPage() {
  const [communications, setCommunications] = useState<Communication[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<{
    sentiment?: string
    requires_attention?: boolean
    contains_grievance?: boolean
  }>({})

  useEffect(() => {
    loadCommunications()
  }, [filter])

  const loadCommunications = async () => {
    setLoading(true)
    try {
      const data = await communicationAPI.list(filter)
      setCommunications(data)
    } catch (error) {
      console.error('Error loading communications:', error)
    } finally {
      setLoading(false)
    }
  }

  const getSentimentColor = (sentiment: string | null) => {
    switch (sentiment) {
      case 'positive':
      case 'supportive':
        return 'bg-green-100 text-green-800'
      case 'negative':
      case 'angry':
        return 'bg-red-100 text-red-800'
      case 'concerned':
        return 'bg-yellow-100 text-yellow-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16 items-center">
            <Link href="/" className="text-xl font-bold text-gray-900">
              Stakeholder Extraction
            </Link>
            <div className="flex gap-4">
              <Link href="/communications" className="text-blue-600 hover:text-blue-800 font-medium">
                Communications
              </Link>
              <Link href="/stakeholders" className="text-blue-600 hover:text-blue-800">
                Stakeholders
              </Link>
              <Link href="/commitments" className="text-blue-600 hover:text-blue-800">
                Commitments
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">Communications</h1>

          <div className="bg-white rounded-lg shadow p-4 flex gap-4 items-center flex-wrap">
            <div>
              <label className="text-sm font-medium text-gray-700 mr-2">Sentiment:</label>
              <select
                value={filter.sentiment || ''}
                onChange={(e) => setFilter({ ...filter, sentiment: e.target.value || undefined })}
                className="border border-gray-300 rounded-md px-3 py-1.5"
              >
                <option value="">All</option>
                <option value="positive">Positive</option>
                <option value="neutral">Neutral</option>
                <option value="negative">Negative</option>
                <option value="concerned">Concerned</option>
                <option value="angry">Angry</option>
                <option value="supportive">Supportive</option>
              </select>
            </div>

            <div className="flex items-center">
              <input
                type="checkbox"
                id="requires_attention"
                checked={filter.requires_attention || false}
                onChange={(e) => setFilter({ ...filter, requires_attention: e.target.checked || undefined })}
                className="mr-2"
              />
              <label htmlFor="requires_attention" className="text-sm font-medium text-gray-700">
                Requires Attention
              </label>
            </div>

            <div className="flex items-center">
              <input
                type="checkbox"
                id="contains_grievance"
                checked={filter.contains_grievance || false}
                onChange={(e) => setFilter({ ...filter, contains_grievance: e.target.checked || undefined })}
                className="mr-2"
              />
              <label htmlFor="contains_grievance" className="text-sm font-medium text-gray-700">
                Contains Grievance
              </label>
            </div>

            <button
              onClick={() => setFilter({})}
              className="ml-auto text-sm text-blue-600 hover:text-blue-800"
            >
              Clear Filters
            </button>
          </div>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            <p className="mt-4 text-gray-600">Loading communications...</p>
          </div>
        ) : communications.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <p className="text-gray-600">No communications found. Upload a document to get started.</p>
            <Link href="/" className="mt-4 inline-block text-blue-600 hover:text-blue-800">
              Upload Document
            </Link>
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow overflow-hidden">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Subject
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Date
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Sentiment
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Issues
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Flags
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {communications.map((comm) => (
                  <tr key={comm.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4">
                      <Link href={`/communications/${comm.id}`} className="text-blue-600 hover:text-blue-800">
                        {comm.subject || 'Untitled Communication'}
                      </Link>
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500">
                      {comm.communication_type.replace('_', ' ')}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500">
                      {comm.communication_date
                        ? format(new Date(comm.communication_date), 'MMM d, yyyy')
                        : '-'}
                    </td>
                    <td className="px-6 py-4">
                      {comm.overall_sentiment && (
                        <span className={`px-2 py-1 text-xs font-medium rounded ${getSentimentColor(comm.overall_sentiment)}`}>
                          {comm.overall_sentiment}
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500">
                      {comm.num_issues} issues, {comm.num_commitments} commitments
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex gap-2">
                        {comm.requires_immediate_attention && (
                          <span className="px-2 py-1 text-xs font-medium rounded bg-red-100 text-red-800">
                            Urgent
                          </span>
                        )}
                        {comm.contains_grievance && (
                          <span className="px-2 py-1 text-xs font-medium rounded bg-orange-100 text-orange-800">
                            Grievance
                          </span>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </main>
    </div>
  )
}
