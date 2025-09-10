import React from 'react';

interface AudioVisualizerProps {
  audioData: Uint8Array;
}

export function AudioVisualizer({ audioData }: AudioVisualizerProps) {
  const barCount = 32;
  const bars = [];

  for (let i = 0; i < barCount; i++) {
    const index = Math.floor((audioData.length / barCount) * i);
    const value = audioData[index] || 0;
    const height = Math.max(2, (value / 255) * 100); // min-height of 2px
    bars.push(
      <div
        key={i}
        className="w-4 bg-green-400"
        style={{ height: `${height}%` }}
      ></div>
    );
  }

  return (
    <div className="flex items-end justify-center w-full max-w-md h-32 p-4 bg-gray-900 rounded-lg shadow-inner">
      {bars}
    </div>
  );
}