// components/StatusIndicator.tsx
import React from 'react';

export type AppState =
  | 'INITIALIZING'
  | 'NO_MIC'
  | 'LISTENING'
  | 'SPEAKING'
  | 'TRANSLATING'
  | 'ERROR';

interface StatusIndicatorProps {
  state: AppState;
  message?: string;
}

export function StatusIndicator({ state, message }: StatusIndicatorProps) {
  const stateStyles: Record<AppState, { color: string; text: string }> = {
    INITIALIZING: { color: 'bg-yellow-500', text: 'INITIALIZING VAD...' },
    NO_MIC: { color: 'bg-red-600', text: 'MICROPHONE NOT FOUND' },
    LISTENING: { color: 'bg-green-500', text: 'SYSTEM ACTIVE | LISTENING' },
    SPEAKING: { color: 'bg-blue-500', text: 'SPEAKING DETECTED...' },
    TRANSLATING: { color: 'bg-purple-500', text: 'TRANSLATING...' },
    ERROR: { color: 'bg-red-700', text: 'ERROR' },
  };

  const { color, text } = stateStyles[state];

  return (
    <div className="w-full max-w-2xl p-4 rounded-lg shadow-lg bg-gray-800 text-white text-center">
      <div className="flex items-center justify-center">
        <span className={`w-4 h-4 rounded-full mr-3 animate-pulse ${color}`}></span>
        <span className="text-xl font-semibold tracking-wider">{text}</span>
      </div>
      {state === 'ERROR' && message && (
        <p className="mt-2 text-sm text-red-300">{message}</p>
      )}
    </div>
  );
}