export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://127.0.0.1:8000';

// One conversation id per browser tab, so the backend remembers earlier messages (origin, dates, interests...).
function threadId(): string {
  if (typeof window === 'undefined') return 'default';
  let id = sessionStorage.getItem('trip_thread');
  if (!id) {
    id = crypto.randomUUID();
    sessionStorage.setItem('trip_thread', id);
  }
  return id;
}

export async function sendMessage(message: string) {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, thread_id: threadId() }),
  });

  if (!response.ok) {
    let detail = 'Failed to send message';
    try {
      detail = (await response.json()).detail ?? detail;
    } catch {}
    throw new Error(typeof detail === 'string' ? detail : 'Failed to send message');
  }

  return response.json();
}

/** Start a new trip: forget the conversation on the server and use a fresh thread id. */
export async function resetConversation() {
  const old = threadId();
  sessionStorage.removeItem('trip_thread');
  await fetch(`${API_URL}/chat/${old}`, { method: 'DELETE' }).catch(() => {});
}
