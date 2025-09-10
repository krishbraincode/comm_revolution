import React, { useState, useEffect, useRef } from 'react';
import { useVAD } from '@ricky0123/vad-react';
import { useGeolocation, Coordinates } from '../hooks/useGeolocation';
import { StatusIndicator, AppState } from './StatusIndicator';
import { AudioVisualizer } from './AudioVisualizer';

export function CommunicationInterface() {
  const [appState, setAppState] = useState<AppState>('INITIALIZING');
  const [errorMessage, setErrorMessage] = useState('');
  const [audioData, setAudioData] = useState(new Uint8Array(0));
  const audioChunksRef = useRef<Blob[]>([]);

  const { coords, error: geoError } = useGeolocation();
  
  const vad = useVAD({
    onSpeechStart: () => {
      console.log('Speech started');
      setAppState('SPEAKING');
      audioChunksRef.current = []; // Clear previous recording
    },
    onSpeechEnd: (audio) => {
      console.log('Speech ended');
      const audioBlob = new Blob([audio], { type: 'audio/wav' });
      handleTranslation(audioBlob, coords);
    },
    onMicData: (data) => {
      setAudioData(data);
    },
    onVADMisfire: () => {
      console.log("VAD misfire, speech not detected.");
      setAppState('LISTENING');
    }
  });

  useEffect(() => {
    if (vad.loading) setAppState('INITIALIZING');
    else if (vad.errored) {
      setAppState('ERROR');
      setErrorMessage(vad.errored.message);
    } else if (vad.userSpeaking === false) {
      setAppState('LISTENING');
    }
  }, [vad.loading, vad.errored, vad.userSpeaking]);

  const handleTranslation = async (audioBlob: Blob, location: Coordinates | null) => {
    if (!location) {
      setAppState('ERROR');
      setErrorMessage('Cannot translate without location data.');
      return;
    }

    setAppState('TRANSLATING');
    
    const formData = new FormData();
    formData.append('lat', location.lat.toString());
    formData.append('lon', location.lon.toString());
    formData.append('audio_file', audioBlob, 'pilot_audio.wav');
    
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}/translate-direct/`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Server responded with status: ${response.status}`);
      }

      const translatedAudioBlob = await response.blob();
      const audioUrl = URL.createObjectURL(translatedAudioBlob);
      const audio = new Audio(audioUrl);
      audio.play();

      // Once playback is done, revert to listening
      audio.onended = () => {
        setAppState('LISTENING');
        URL.revokeObjectURL(audioUrl);
      };
      
    } catch (error: any) {
      console.error('Translation API error:', error);
      setAppState('ERROR');
      setErrorMessage(error.message || 'Failed to fetch translation.');
    }
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-900 text-white p-4 space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold">Aviation S2ST Interface</h1>
        <p className="text-gray-400">Hands-Free Voice Communication</p>
      </div>
      
      <StatusIndicator state={appState} message={errorMessage || geoError || ''} />

      <AudioVisualizer audioData={audioData} />

      <div className="w-full max-w-2xl p-4 rounded-lg shadow-lg bg-gray-800 text-center">
        <h2 className="text-lg font-semibold mb-2">System Information</h2>
        <p>
          Location: {coords ? `${coords.lat.toFixed(4)}, ${coords.lon.toFixed(4)}` : 'Acquiring...'}
        </p>
        <p>Microphone Status: {vad.listening ? 'Active' : 'Inactive'}</p>
      </div>
    </div>
  );
}