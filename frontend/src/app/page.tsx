'use client'

import { useState } from 'react'
import Link from 'next/link'
import { documentAPI } from '@/lib/api'

export default function Home() {
  const [uploading, setUploading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState<string>('')
  const [uploadedDocId, setUploadedDocId] = useState<number | null>(null)

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    setUploadStatus('Uploading and processing...')

    try {
      const result = await documentAPI.upload(file)
      setUploadStatus(`Successfully processed: ${result.filename}`)
      setUploadedDocId(result.id)
    } catch (error) {
      setUploadStatus(`Error: ${error}`)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16 items-center">
            <h1 className="text-xl font-bold text-gray-900">
              Stakeholder Communication Extraction System
            </h1>
            <div className="flex gap-4">
              <Link href="/communications" className="text-blue-600 hover:text-blue-800">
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
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Upload Document for Analysis
          </h2>
          <p className="text-gray-600 mb-6">
            Upload stakeholder communications (emails, letters, meeting minutes, etc.) to automatically extract
            structured information including issues, commitments, action items, and sentiment analysis.
          </p>

          <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-gray-400 transition">
            <input
              type="file"
              onChange={handleFileUpload}
              disabled={uploading}
              accept=".pdf,.docx,.doc,.txt,.eml"
              className="hidden"
              id="file-upload"
            />
            <label
              htmlFor="file-upload"
              className="cursor-pointer inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400"
            >
              {uploading ? 'Processing...' : 'Choose File'}
            </label>
            <p className="mt-2 text-sm text-gray-500">
              Supports: PDF, DOCX, TXT, EML (Max 50MB)
            </p>
          </div>

          {uploadStatus && (
            <div className={`mt-4 p-4 rounded-md ${
              uploadStatus.includes('Error')
                ? 'bg-red-50 text-red-800'
                : 'bg-green-50 text-green-800'
            }`}>
              {uploadStatus}
              {uploadedDocId && (
                <div className="mt-2">
                  <Link
                    href={`/communications?doc=${uploadedDocId}`}
                    className="text-blue-600 hover:text-blue-800 underline"
                  >
                    View extracted information
                  </Link>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Automated Extraction
            </h3>
            <p className="text-gray-600">
              Uses Claude AI to automatically extract stakeholders, issues, commitments, and action items from your documents.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Sentiment Analysis
            </h3>
            <p className="text-gray-600">
              Analyzes the tone and sentiment of communications to identify concerns and prioritize responses.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Commitment Tracking
            </h3>
            <p className="text-gray-600">
              Automatically identifies and tracks commitments with deadlines to ensure accountability.
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}
