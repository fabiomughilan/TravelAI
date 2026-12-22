"use client";

import { useCallback } from 'react';
import { sendMessage } from './api';
import { useChatStore } from './store';

/** Sends a chat message and applies the response (reply text, warnings, trip packages) to the store. */
export function useChat() {
  const addMessage = useChatStore((s) => s.addMessage);
  const setLoading = useChatStore((s) => s.setLoading);
  const setInput = useChatStore((s) => s.setInput);
  const setTrip = useChatStore((s) => s.setTrip);

  return useCallback(
    async (text: string) => {
      const t = text.trim();
      if (!t) return;
      const id = Date.now();
      addMessage({ id: String(id), role: 'user', content: t });
      setInput('');
      setLoading(true);
      try {
        const data = await sendMessage(t);
        addMessage({ id: String(id + 1), role: 'ai', content: data.response });
        if (data.state?.warnings?.length) {
          addMessage({ id: String(id + 2), role: 'ai', content: `Note: ${data.state.warnings.join(' ')}` });
        }
        if (data.state?.packages) {
          setTrip(data.state.packages, data.state.recommended_package || 'standard');
        }
      } catch (error) {
        addMessage({
          id: String(id + 1),
          role: 'ai',
          content: error instanceof Error && error.message ? error.message : 'Sorry, I could not reach the server.',
        });
      } finally {
        setLoading(false);
      }
    },
    [addMessage, setInput, setLoading, setTrip],
  );
}
