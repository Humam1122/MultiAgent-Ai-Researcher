import React from 'react'
import { CheckCircle, Clock, AlertCircle, FileText, Search, BookOpen, Award } from 'lucide-react'

interface ResearchProgressProps {
  isActive: boolean
  currentResearch: any
}

const STEPS = [
  { id: 'search', label: 'Web Search', icon: Search, desc: 'Identifying relevant sources' },
  { id: 'reader', label: 'Content Analysis', icon: BookOpen, desc: 'Scraping and extracting data' },
  { id: 'research', label: 'Report Generation', icon: FileText, desc: 'Synthesizing findings' },
  { id: 'critic', label: 'Quality Review', icon: Award, desc: 'Critiquing and scoring' },
]

export const ResearchProgress: React.FC<ResearchProgressProps> = ({ isActive, currentResearch }) => {
  const progress = currentResearch?.result?.metadata?.steps_completed || 0
  const totalSteps = 4

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="px-5 py-4 border-b border-gray-800">
        <div className="flex items-center justify-between">
          <div>
            <div className="font-semibold">Research Progress</div>
            <div className="text-xs text-gray-400">Real-time pipeline status</div>
          </div>
          {isActive && (
            <div className="text-xs px-2.5 py-0.5 bg-blue-900/30 text-blue-400 rounded-full">
              RUNNING
            </div>
          )}
        </div>
      </div>

      {/* Pipeline Steps */}
      <div className="p-5 space-y-4 flex-1">
        {STEPS.map((step, index) => {
          const Icon = step.icon
          const isCompleted = progress > index
          const isActiveStep = isActive && progress === index
          const isPending = !isActive || progress < index

          return (
            <div 
              key={step.id}
              className={`progress-step flex gap-4 p-4 rounded-2xl border transition-all ${
                isCompleted ? 'border-green-900/50 bg-green-950/20' : 
                isActiveStep ? 'border-blue-900/50 bg-blue-950/10' : 
                'border-gray-800 bg-[#0f0f0f]'
              }`}
            >
              <div className={`w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0 ${
                isCompleted ? 'bg-green-600' : 
                isActiveStep ? 'bg-blue-600' : 'bg-gray-800'
              }`}>
                {isCompleted ? (
                  <CheckCircle className="w-4 h-4" />
                ) : isActiveStep ? (
                  <Clock className="w-4 h-4 animate-pulse" />
                ) : (
                  <Icon className="w-4 h-4 text-gray-400" />
                )}
              </div>
              
              <div className="flex-1 pt-0.5">
                <div className="font-medium text-sm flex items-center gap-2">
                  {step.label}
                  {isActiveStep && <span className="text-xs text-blue-400">• Active</span>}
                </div>
                <div className="text-xs text-gray-400 mt-0.5">{step.desc}</div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Stats / Metadata */}
      {currentResearch?.result && (
        <div className="p-5 border-t border-gray-800 bg-[#0a0a0a]">
          <div className="text-xs text-gray-400 mb-3">FINAL METADATA</div>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-400">Provider</span>
              <span className="font-mono text-xs">{currentResearch.result.metadata?.provider}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Sources</span>
              <span>{currentResearch.result.sources?.length || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Status</span>
              <span className={currentResearch.result.status === 'completed' ? 'text-green-400' : 'text-red-400'}>
                {currentResearch.result.status}
              </span>
            </div>
          </div>
        </div>
      )}

      {!currentResearch && !isActive && (
        <div className="p-5 text-center text-xs text-gray-500">
          Pipeline steps will appear here during research.
        </div>
      )}
    </div>
  )
}