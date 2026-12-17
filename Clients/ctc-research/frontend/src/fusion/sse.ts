/**
 * Project SSE helper.
 *
 * Replaces the missing `@fusion/modules/sse` package with a thin wrapper
 * around the browser's native EventSource, wired to the project's own
 * static/backend endpoints. Keeps the previous public surface so
 * `src/fusion/index.ts` keeps compiling against it.
 */

export interface SSEClient {
  onmessage: ((event: MessageEvent) => void) | null;
  onerror: ((event: Event) => void) | null;
  close: () => void;
}

export interface SSEClientOptions {
  url?: string;
  keepAlive?: boolean;
}

export interface SSEHandlers {
  onmessage?: (event: MessageEvent) => void;
  onerror?: (event: Event) => void;
}

function createEventSource(url: string): EventSource | null {
  try {
    return new EventSource(url);
  } catch {
    return null;
  }
}

export function createSSEClient(
  url: string,
  handlers: SSEHandlers,
  _options?: SSEClientOptions
): SSEClient {
  const source = createEventSource(url);
  const client: SSEClient = {
    onmessage: null,
    onerror: null,
    close() {
      source?.close();
    },
  };

  if (!source) return client;

  source.onmessage = (event) => {
    if (handlers.onmessage) handlers.onmessage(event);
    if (client.onmessage) client.onmessage(event);
  };

  source.onerror = (event) => {
    if (handlers.onerror) handlers.onerror(event);
    if (client.onerror) client.onerror(event);
    // Close after the first error so callers can retry with a fresh client.
    client.close();
  };

  return client;
}
