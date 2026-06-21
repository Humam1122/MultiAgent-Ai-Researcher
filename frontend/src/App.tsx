import { useState, useEffect } from 'react'
import { Sidebar } from './components/Sidebar'
import { ChatInterface } from './components/ChatInterface'
import { ResearchProgress } from './components/ResearchProgress'
import { useResearchStore } from './store/researchStore'

function App() {
  const [isResearching, setIsResearching] = useState(false)
  const { currentResearch, conversations, addConversation, setCurrentResearch } = useResearchStore()
  
  const [availableProviders, setAvailableProviders] = useState<Record<string, string[]>>({})
  const [activeProvider, setActiveProvider] = useState<string>('groq')
  const [activeModel, setActiveModel] = useState<string>('qwen/qwen3-32b')

  // Fetch available models on load
  useEffect(() => {
    const fetchProviders = async () => {
      try {
        const res = await fetch('http://localhost:8000/api/providers')
        if (res.ok) {
          const data = await res.json()
          setAvailableProviders(data.available_providers || {})
          setActiveProvider(data.active_provider || 'groq')
          setActiveModel(data.active_model || 'qwen/qwen3-32b')
        }
      } catch (err) {
        console.error('Failed to fetch providers:', err)
      }
    }
    fetchProviders()
  }, [])

  const handleModelChange = async (provider: string, model: string) => {
    try {
      const res = await fetch(`http://localhost:8000/api/switch-provider?provider=${provider}&model=${model}`, {
        method: 'POST'
      })
      if (res.ok) {
        const data = await res.json()
        setActiveProvider(data.new_provider)
        setActiveModel(data.new_model)
      }
    } catch (err) {
      console.error('Failed to switch provider:', err)
    }
  }

  const handleNewResearch = async (topic: string) => {
    if (!topic.trim()) return

    setIsResearching(true)
    const convId = Date.now().toString()
    
    // Create new conversation with running state
    const newConversation = {
      id: convId,
      topic: topic.trim(),
      timestamp: new Date().toISOString(),
      result: {
        report: "",
        feedback: "",
        sources: [],
        metadata: {
          steps_completed: 0,
          provider: activeProvider,
          model: activeModel
        },
        status: "running"
      }
    }
    
    addConversation(newConversation)
    setCurrentResearch(newConversation)

    try {
      // Use the SSE streaming endpoint
      const response = await fetch('http://localhost:8000/api/research/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic: topic.trim() })
      })

      if (!response.ok) {
        throw new Error('Research failed')
      }

      const reader = response.body?.getReader()
      if (!reader) throw new Error('No reader')

      const decoder = new TextDecoder()
      let buffer = ''

      let doneStreaming = false
      while (true) {
        if (doneStreaming) break
        const { value, done } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          const trimmed = line.trim()
          if (!trimmed) continue

          if (trimmed.startsWith('data: ')) {
            const dataStr = trimmed.slice(6)
            if (dataStr === '[DONE]') {
              doneStreaming = true
              break
            }

            try {
              const parsed = JSON.parse(dataStr)
              if (parsed.type === 'progress') {
                const progressUpdate = parsed.data
                let stepsCompleted = 0
                if (progressUpdate.step === 'search') {
                  stepsCompleted = progressUpdate.status === 'completed' ? 1 : 0
                } else if (progressUpdate.step === 'reader') {
                  stepsCompleted = progressUpdate.status === 'completed' ? 2 : 1
                } else if (progressUpdate.step === 'research') {
                  stepsCompleted = progressUpdate.status === 'completed' ? 3 : 2
                } else if (progressUpdate.step === 'critic') {
                  stepsCompleted = progressUpdate.status === 'completed' ? 4 : 3
                } else if (progressUpdate.step === 'pipeline') {
                  stepsCompleted = progressUpdate.status === 'completed' ? 4 : 4
                }

                // Update steps_completed in store
                const currentConv = useResearchStore.getState().conversations.find(c => c.id === convId)
                if (currentConv) {
                  useResearchStore.getState().updateConversation(convId, {
                    result: {
                      ...currentConv.result,
                      metadata: {
                        ...currentConv.result?.metadata,
                        steps_completed: stepsCompleted
                      }
                    }
                  })
                }
              } else if (parsed.type === 'result') {
                const finalResult = parsed.data
                // Update final result in store
                useResearchStore.getState().updateConversation(convId, {
                  result: finalResult
                })
              } else if (parsed.type === 'error') {
                const errorMessage = parsed.message || 'Unknown error occurred during research'
                useResearchStore.getState().updateConversation(convId, {
                  result: {
                    report: `### Research Failed\n\nAn error occurred while running the research pipeline:\n\n> ${errorMessage}`,
                    feedback: `Error details: ${errorMessage}`,
                    sources: [],
                    metadata: { steps_completed: 0 },
                    status: "error"
                  }
                })
                doneStreaming = true
                break
              }
            } catch (e) {
              console.error('Error parsing SSE line:', e)
            }
          }
        }
      }
    } catch (error) {
      console.error('Research error:', error)
      useResearchStore.getState().updateConversation(convId, {
        result: {
          report: "Report generation failed due to an error.",
          feedback: String(error),
          sources: [],
          metadata: { steps_completed: 0 },
          status: "error"
        }
      })
    } finally {
      setIsResearching(false)
    }
  }

  const handleSelectConversation = (conv: any) => {
    setCurrentResearch(conv)
  }

  return (
    <div className="flex h-screen bg-[#0a0a0a] text-white overflow-hidden">
      {/* Left Sidebar - Conversation History */}
      <Sidebar 
        conversations={conversations} 
        onSelect={handleSelectConversation}
        currentId={currentResearch?.id}
        onNewResearch={() => setCurrentResearch(null)}
        onDeleteConversation={(id) => useResearchStore.getState().deleteConversation(id)}
        onClearHistory={() => useResearchStore.getState().clearHistory()}
        availableProviders={availableProviders}
        activeProvider={activeProvider}
        activeModel={activeModel}
        onModelChange={handleModelChange}
      />

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        <ChatInterface 
          onSubmit={handleNewResearch}
          isResearching={isResearching}
          currentResearch={currentResearch}
        />
      </div>

      {/* Right Panel - Research Progress & Results */}
      <div className="w-96 border-l border-gray-800 bg-[#111111] flex flex-col">
        <ResearchProgress 
          isActive={isResearching}
          currentResearch={currentResearch}
        />
      </div>
    </div>
  )
}

export default App