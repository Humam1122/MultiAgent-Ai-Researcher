export interface ResearchRequest {
  topic: string
}

export interface Source {
  title: string
  url: string
  snippet?: string
  relevance_score?: number
}

export interface ResearchResponse {
  report: string
  feedback: string
  sources: Source[]
  metadata: Record<string, any>
  status: string
  timestamp: string
}

export interface Conversation {
  id: string
  topic: string
  timestamp: string
  result?: ResearchResponse
}