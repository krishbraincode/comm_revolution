mport { useState, useEffect, useRef } from 'react';
import dynamic from 'next/dynamic';
import io from 'socket.io-client';

// Dynamically import the map component
const MapDisplay = dynamic(() => import('../components/MapDisplay'), { ssr: false });

const BACKEND_URL = "http://localhost:5001";

export default function Home() {
  const [socket, setSocket] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [aircraftPosition, setAircraftPosition] = useState({ lat: 51.505, lng: -0.09 });
  const [nearestAirport, setNearestAirport] = useState(null);
  const [transcript, setTranscript] = useState([]);
  const [status, setStatus] = useState("Disconnected");

  const mediaRecorderRef = useRef(null);

  useEffect(() => {
    // Connect to the backend WebSocket server
    const newSocket = io(BACKEND_URL);
    setSocket(newSocket);

    newSocket.on('connect', () => setStatus(`Connected to ${BACKEND_URL}`));
    newSocket.on('disconnect', () => setStatus("Disconnected"));

    // Listen for final results from the backend
    newSocket.on('translation_complete', (data) => {
      console.log('Translation complete:', data);
      setTranscript(prev => [...prev, { type: 'final', ...data }]);
      
      // Play the translated audio
      const audio = new Audio(`data:audio/mp3;base64,${data.audio_b64}`);
      audio.play();
    });
    
    // Listen for interim STT results
    newSocket.on('stt_result', (data) => {
        setTranscript(prev => [...prev, { type: 'interim', text: data.text }]);
    });

    // Listen for errors
    newSocket.on('error', (data) => {
        console.error("Backend Error:", data.message);
        setStatus(`Error: ${data.message}`);
    });

    // Fetch nearest airport on initial load
    fetchNearestAirport(aircraftPosition);

    return () => newSocket.close();
  }, []);

  const fetchNearestAirport = async (position) => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/nearest-airport`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ lat: position.lat, lon: position.lng }),
      });
      const data = await response.json();
      if(response.ok) {
        setNearestAirport(data);
        setStatus(`Nearest airport: ${data.name} (${data.language.toUpperCase()})`);
      } else {
        throw new Error(data.error);
      }
    } catch (error) {
      console.error("Failed to fetch nearest airport:", error);
      setStatus("Error finding airport.");
    }
  };

  const handleStartRecording = async () => {
    if (!nearestAirport) {
        alert("Cannot start communication: Nearest airport not determined.");
        return;
    }
    setIsRecording(true);
    setStatus("Recording... Speak now.");
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorderRef.current = new MediaRecorder(stream);
    
    mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0 && socket) {
            // Send audio chunk to backend for processing
            socket.emit('process_audio', {
                audio: event.data,
                target_lang: nearestAirport.language,
            });
        }
    };
    
    mediaRecorderRef.current.start(3000); // Send data every 3 seconds
  };

  const handleStopRecording = () => {
    setIsRecording(false);
    setStatus(`Stopped recording. Awaiting final translation...`);
    if (mediaRecorderRef.current) {
      mediaRecorderRef.current.stop();
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
    }
  };

  return (
    <div className="container">
      <header>
        <h1>Aviation Communication Translator</h1>
        <p className="status">Status: <span>{status}</span></p>
      </header>

      <main>
        <section className="map-section">
          <h2>Aircraft & Airport Location</h2>
          <MapDisplay aircraftPosition={aircraftPosition} nearestAirport={nearestAirport} />
        </section>

        <section className="controls-section">
          <h2>Communication Controls</h2>
          <button onClick={handleStartRecording} disabled={isRecording}>
            Start Communication
          </button>
          <button onClick={handleStopRecording} disabled={!isRecording}>
            Stop Communication
          </button>
        </section>

        <section className="transcript-section">
          <h2>Live Transcript</h2>
          <div className="transcript-log">
            {transcript.map((item, index) => (
              <div key={index} className={`log-item ${item.type}`}>
                {item.type === 'interim' && <p><strong>Pilot (Recognized):</strong> {item.text}</p>}
                {item.type === 'final' && (
                  <>
                    <p><strong>Pilot (Final):</strong> {item.original_text}</p>
                    <p><strong>ATC (Translated to {nearestAirport?.language.toUpperCase()}):</strong> {item.translated_text}</p>
                  </>
                )}
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}