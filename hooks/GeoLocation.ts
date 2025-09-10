// hooks/useGeolocation.ts
import { useState, useEffect } from 'react';

export interface Coordinates {
  lat: number;
  lon: number;
}

export function useGeolocation() {
  const [coords, setCoords] = useState<Coordinates | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!navigator.geolocation) {
      setError("Geolocation is not supported by your browser.");
      return;
    }

    const watcher = navigator.geolocation.watchPosition(
      (position) => {
        setCoords({
          lat: position.coords.latitude,
          lon: position.coords.longitude,
        });
        setError(null);
      },
      (err) => {
        setError(`Geolocation error: ${err.message}`);
      }
    );

    // Clean up the watcher when the component unmounts
    return () => navigator.geolocation.clearWatch(watcher);
  }, []);

  return { coords, error };
}