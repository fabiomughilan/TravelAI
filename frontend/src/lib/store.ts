import { create } from 'zustand';
import type { Packages } from './types';

export type Message = { id: string; role: 'user' | 'ai'; content: string };
export type View = 'packages' | 'itinerary' | 'canvas';

const WELCOME: Message = { id: '1', role: 'ai', content: 'Hello! I am your AI trip planner. Where would you like to go?' };

interface ChatState {
  messages: Message[];
  isLoading: boolean;
  input: string;
  packages: Packages | null;
  selectedPackage: string;
  recommended: string | null;
  view: View;
  setInput: (input: string) => void;
  addMessage: (message: Message) => void;
  setLoading: (isLoading: boolean) => void;
  setTrip: (packages: Packages, recommended: string) => void;
  selectPackage: (name: string, view?: View) => void;
  setView: (view: View) => void;
  reset: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [WELCOME],
  isLoading: false,
  input: '',
  packages: null,
  selectedPackage: 'standard',
  recommended: null,
  view: 'packages',
  setInput: (input) => set({ input }),
  addMessage: (message) => set((s) => ({ messages: [...s.messages, message] })),
  setLoading: (isLoading) => set({ isLoading }),
  setTrip: (packages, recommended) => set({ packages, recommended, selectedPackage: recommended, view: 'packages' }),
  selectPackage: (name, view) => set((s) => ({ selectedPackage: name, view: view ?? s.view })),
  setView: (view) => set({ view }),
  reset: () => set({ messages: [WELCOME], isLoading: false, input: '', packages: null, recommended: null, selectedPackage: 'standard', view: 'packages' }),
}));
