import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export interface Conversation {
  id: string
  topic: string
  timestamp: string
  result?: any
}

interface ResearchStore {
  conversations: Conversation[]
  currentResearch: Conversation | null
  addConversation: (conv: Conversation) => void
  setCurrentResearch: (conv: Conversation | null) => void
  clearHistory: () => void
  deleteConversation: (id: string) => void
  updateConversation: (id: string, updates: Partial<Conversation>) => void
}

export const useResearchStore = create<ResearchStore>()(
  persist(
    (set) => ({
      conversations: [],
      currentResearch: null,
      
      addConversation: (conv) => 
        set((state) => ({
          conversations: [conv, ...state.conversations].slice(0, 20), // Keep last 20
          currentResearch: conv
        })),
      
      setCurrentResearch: (conv) => set({ currentResearch: conv }),
      
      clearHistory: () => set({ conversations: [], currentResearch: null }),

      deleteConversation: (id) => set((state) => {
        const conversations = state.conversations.filter(c => c.id !== id)
        let currentResearch = state.currentResearch
        if (currentResearch?.id === id) {
          currentResearch = conversations[0] || null
        }
        return { conversations, currentResearch }
      }),

      updateConversation: (id, updates) => set((state) => {
        const conversations = state.conversations.map(c => 
          c.id === id ? { ...c, ...updates } : c
        )
        const currentResearch = state.currentResearch?.id === id 
          ? { ...state.currentResearch, ...updates } 
          : state.currentResearch
        return { conversations, currentResearch }
      })
    }),
    {
      name: 'research-history-storage',
    }
  )
)