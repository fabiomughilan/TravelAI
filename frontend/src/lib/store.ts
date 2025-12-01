import { create } from 'zustand';
import { Node, Edge } from 'reactflow';

export type Message = {
  id: string;
  role: 'user' | 'ai';
  content: string;
};

interface ChatState {
  messages: Message[];
  isLoading: boolean;
  input: string;
  nodes: Node[];
  edges: Edge[];
  setInput: (input: string) => void;
  addMessage: (message: Message) => void;
  setLoading: (isLoading: boolean) => void;
  setGraph: (nodes: Node[], edges: Edge[]) => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [
    {
      id: '1',
      role: 'ai',
      content: 'Hello! I am your AI Trip Planner. Where would you like to go?',
    },
  ],
  isLoading: false,
  input: '',
  nodes: [],
  edges: [],
  setInput: (input) => set({ input }),
  addMessage: (message) =>
    set((state) => ({ messages: [...state.messages, message] })),
  setLoading: (isLoading) => set({ isLoading }),
  setGraph: (nodes, edges) => set({ nodes, edges }),
}));
