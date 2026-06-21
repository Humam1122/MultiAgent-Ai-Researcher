import React, { useState, useRef, useEffect } from 'react'
import { Send, Loader2, Bot, User } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism'

interface ChatInterfaceProps {
  onSubmit: (topic: string) => void
  isResearching: boolean
  currentResearch: any
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({ 
  onSubmit, 
  isResearching, 
  currentResearch 
}) => {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (input.trim() && !isResearching) {
      onSubmit(input.trim())
      setInput('')
    }
  }

  // Auto-scroll to bottom when new content arrives
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [currentResearch])

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="border-b border-gray-800 px-6 py-4 flex items-center justify-between bg-[#0a0a0a]">
        <div>
          <h2 className="font-semibold text-xl">Research Assistant</h2>
          <p className="text-sm text-gray-400">Autonomous multi-agent research • Streaming enabled</p>
        </div>
        <div className="flex items-center gap-2 text-xs px-3 py-1 bg-[#1a1a1a] rounded-full border border-gray-700">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-gray-400">Connected to Groq</span>
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto chat-container p-6 space-y-8">
        {!currentResearch && !isResearching && (
          <div className="flex flex-col items-center justify-center h-full text-center max-w-md mx-auto">
            <div className="w-16 h-16 bg-gradient-to-br from-blue-600 to-purple-600 rounded-2xl flex items-center justify-center mb-6">
              <Bot className="w-8 h-8" />
            </div>
            <h3 className="text-2xl font-semibold mb-3">Start a Research Session</h3>
            <p className="text-gray-400 mb-8">
              Enter any topic. The system will autonomously search, analyze, write a report, and critique it.
            </p>
            
            <div className="grid grid-cols-1 gap-2 w-full max-w-xs text-left text-sm">
              {[
                "Impact of AI on software engineering in 2026",
                "Latest breakthroughs in fusion energy",
                "Quantum computing applications in finance"
              ].map((example, i) => (
                <button 
                  key={i}
                  onClick={() => onSubmit(example)}
                  className="px-4 py-3 text-left bg-[#1a1a1a] hover:bg-[#222] border border-gray-800 rounded-xl transition-colors text-sm"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>
        )}

        {isResearching && (
          <div className="flex items-center gap-3 text-gray-400">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Research in progress...</span>
          </div>
        )}

        {currentResearch && (
          <div className="max-w-4xl mx-auto">
            {/* User Message */}
            <div className="flex gap-4 mb-8">
              <div className="w-8 h-8 rounded-full bg-gray-700 flex items-center justify-center flex-shrink-0">
                <User className="w-4 h-4" />
              </div>
              <div className="flex-1 pt-1">
                <div className="font-medium text-sm mb-1 text-gray-300">You</div>
                <div className="prose prose-invert max-w-none">
                  {currentResearch.topic}
                </div>
              </div>
            </div>

            {/* AI Response */}
            <div className="flex gap-4">
              <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center flex-shrink-0">
                <Bot className="w-4 h-4" />
              </div>
              <div className="flex-1">
                <div className="font-medium text-sm mb-3 text-gray-300 flex items-center gap-2">
                  Research AI
                  <span className="text-[10px] px-1.5 py-0.5 bg-blue-900/50 text-blue-400 rounded">Multi-Agent</span>
                </div>
                
                <div className="prose prose-invert max-w-none text-[15px] leading-relaxed">
                  <ReactMarkdown 
                    remarkPlugins={[remarkGfm]}
                    components={{
                      code({ node, className, children, ...props }: any) {
                        const match = /language-(\w+)/.exec(className || '')
                        return match ? (
                          <SyntaxHighlighter
                            style={oneDark as any}
                            language={match[1]}
                            PreTag="div"
                            {...props}
                          >
                            {String(children).replace(/\n$/, '')}
                          </SyntaxHighlighter>
                        ) : (
                          <code className={className} {...props}>
                            {children}
                          </code>
                        )
                      }
                    }}
                  >
                    {currentResearch.result?.report || "Generating report..."}
                  </ReactMarkdown>
                </div>

                {/* Sources */}
                {currentResearch.result?.sources && currentResearch.result.sources.length > 0 && (
                  <div className="mt-8 pt-6 border-t border-gray-800">
                    <div className="text-xs uppercase tracking-widest text-gray-500 mb-3">Sources</div>
                    <div className="space-y-2">
                      {currentResearch.result.sources.map((source: any, index: number) => (
                        <a 
                          key={index}
                          href={source.url} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="block text-sm text-blue-400 hover:text-blue-300 transition-colors source-citation"
                        >
                          [{index + 1}] {source.title} — {source.url}
                        </a>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-800 p-4 bg-[#0a0a0a]">
        <form onSubmit={handleSubmit} className="max-w-4xl mx-auto">
          <div className="relative flex items-center bg-[#1a1a1a] border border-gray-700 focus-within:border-gray-600 rounded-3xl px-2 py-1.5">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Enter a research topic (e.g., 'Future of renewable energy storage')"
              className="flex-1 bg-transparent px-5 py-3 text-base placeholder:text-gray-500 focus:outline-none"
              disabled={isResearching}
            />
            <button
              type="submit"
              disabled={!input.trim() || isResearching}
              className="flex items-center justify-center w-11 h-11 rounded-2xl bg-white text-black disabled:opacity-40 disabled:cursor-not-allowed hover:bg-gray-200 transition-all active:scale-[0.985]"
            >
              {isResearching ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
            </button>
          </div>
          <p className="text-center text-[10px] text-gray-500 mt-3">
            The system will search, read, analyze, report, and critique automatically.
          </p>
        </form>
      </div>
    </div>
  )
}