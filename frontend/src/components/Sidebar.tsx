import React from 'react'
import { MessageSquare, Plus, Clock, Trash2 } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

interface Conversation {
  id: string
  topic: string
  timestamp: string
  result?: any
}

interface SidebarProps {
  conversations: Conversation[]
  onSelect: (conv: Conversation) => void
  currentId?: string
  onNewResearch: () => void
  onDeleteConversation: (id: string) => void
  onClearHistory: () => void
  availableProviders: Record<string, string[]>
  activeProvider: string
  activeModel: string
  onModelChange: (provider: string, model: string) => void
}

export const Sidebar: React.FC<SidebarProps> = ({ 
  conversations, 
  onSelect, 
  currentId,
  onNewResearch,
  onDeleteConversation,
  onClearHistory,
  availableProviders,
  activeProvider,
  activeModel,
  onModelChange
}) => {
  return (
    <div className="w-72 bg-[#111111] border-r border-gray-800 flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-800">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
            <MessageSquare className="w-4 h-4" />
          </div>
          <div>
            <h1 className="font-semibold text-lg">Research AI</h1>
            <p className="text-xs text-gray-400">Multi-Agent System</p>
          </div>
        </div>
      </div>

      {/* New Research Button */}
      <div className="p-4">
        <button 
          onClick={onNewResearch} 
          className="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-white text-black rounded-xl hover:bg-gray-200 transition-colors font-medium text-sm mb-3"
        >
          <Plus className="w-4 h-4" />
          New Research
        </button>
      </div>

      {/* Model Selection */}
      <div className="px-4 pb-4 border-b border-gray-800">
        <label className="block text-[10px] font-bold text-gray-500 uppercase tracking-wider mb-1.5">
          Select LLM Model
        </label>
        <select 
          value={`${activeProvider}:${activeModel}`}
          onChange={(e) => {
            const [prov, mod] = e.target.value.split(':')
            onModelChange(prov, mod)
          }}
          className="w-full bg-[#1a1a1a] border border-gray-800 rounded-xl px-3 py-2.5 text-xs text-gray-200 focus:outline-none focus:border-blue-600 transition-all cursor-pointer hover:bg-gray-800/50"
        >
          {Object.entries(availableProviders).map(([providerName, models]) => (
            <optgroup key={providerName} label={providerName.toUpperCase()}>
              {models.map((modelId) => (
                <option key={modelId} value={`${providerName}:${modelId}`}>
                  {modelId}
                </option>
              ))}
            </optgroup>
          ))}
        </select>
      </div>

      {/* History */}
      <div className="flex-1 overflow-y-auto px-2">
        <div className="px-3 py-2 text-xs font-medium text-gray-400 tracking-wider flex items-center justify-between">
          <span>HISTORY</span>
          {conversations.length > 0 && (
            <button 
              onClick={onClearHistory}
              className="text-[10px] text-gray-500 hover:text-red-400 transition-colors uppercase tracking-wider font-semibold"
            >
              Clear All
            </button>
          )}
        </div>
        
        {conversations.length === 0 ? (
          <div className="px-3 py-8 text-center text-gray-500 text-sm">
            No conversations yet.<br />Start a new research topic.
          </div>
        ) : (
          <div className="space-y-1">
            {conversations.map((conv) => (
              <div key={conv.id} className="relative group">
                <button
                  onClick={() => onSelect(conv)}
                  className={`w-full text-left px-3 py-3 pr-10 rounded-xl transition-all flex flex-col gap-1 ${
                    currentId === conv.id 
                      ? 'bg-[#1f2937] border border-blue-900/50' 
                      : 'hover:bg-[#1a1a1a]'
                  }`}
                >
                  <div className="font-medium text-sm line-clamp-2 pr-2">
                    {conv.topic}
                  </div>
                  <div className="flex items-center gap-1.5 text-xs text-gray-500">
                    <Clock className="w-3 h-3" />
                    {formatDistanceToNow(new Date(conv.timestamp), { addSuffix: true })}
                  </div>
                </button>
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    onDeleteConversation(conv.id)
                  }}
                  className="absolute right-2 top-1/2 -translate-y-1/2 opacity-0 group-hover:opacity-100 transition-opacity p-1.5 text-gray-500 hover:text-red-500 rounded-lg hover:bg-gray-800/50"
                  title="Delete conversation"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-gray-800 text-xs text-gray-500">
        Powered by LangChain 1.x • Groq default
      </div>
    </div>
  )
}