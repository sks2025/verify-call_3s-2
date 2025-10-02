import React, { useRef, useState, useCallback } from 'react';

const LocalVideoTest: React.FC = () => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [status, setStatus] = useState<string>('Ready to test');
  const [logs, setLogs] = useState<string[]>([]);

  const addLog = (message: string) => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, `[${timestamp}] ${message}`]);
  };

  const startVideo = useCallback(async () => {
    try {
      addLog('Requesting camera access...');
      setStatus('Requesting camera access...');

      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: { 
          width: { ideal: 1280 }, 
          height: { ideal: 720 }, 
          frameRate: { ideal: 30 } 
        },
        audio: { 
          echoCancellation: true, 
          noiseSuppression: true,
          autoGainControl: true
        }
      });

      addLog(`✅ Got stream: ${mediaStream.id}`);
      addLog(`📹 Video tracks: ${mediaStream.getVideoTracks().length}`);
      addLog(`🎤 Audio tracks: ${mediaStream.getAudioTracks().length}`);
      
      setStream(mediaStream);

      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
        addLog('Set video srcObject');
        
        // Force video to play
        await videoRef.current.play();
        addLog('✅ Video started playing');
        setStatus('✅ Video is playing');
        
        // Add event listeners
        videoRef.current.onloadedmetadata = () => {
          addLog('📹 Video metadata loaded');
        };
        
        videoRef.current.oncanplay = () => {
          addLog('📹 Video can play');
        };
        
        videoRef.current.onplay = () => {
          addLog('▶️ Video started playing');
        };
        
        videoRef.current.onerror = (error) => {
          addLog(`❌ Video error: ${error}`);
        };
      }
    } catch (error) {
      addLog(`❌ Error: ${error}`);
      setStatus('❌ Failed to access camera');
    }
  }, []);

  const stopVideo = useCallback(() => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
      addLog('🛑 Video stopped');
      setStatus('Video stopped');
    }
    
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
  }, [stream]);

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">📹 Local Video Test</h1>
      
      <div className={`p-4 rounded-lg mb-4 ${
        status.includes('✅') ? 'bg-green-100 text-green-800' :
        status.includes('❌') ? 'bg-red-100 text-red-800' :
        'bg-blue-100 text-blue-800'
      }`}>
        {status}
      </div>

      <div className="space-x-2 mb-4">
        <button
          onClick={startVideo}
          className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600"
        >
          Start Video
        </button>
        <button
          onClick={stopVideo}
          className="bg-red-500 text-white px-4 py-2 rounded hover:bg-red-600"
        >
          Stop Video
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Video Display */}
        <div className="bg-gray-100 border rounded-lg p-4">
          <h3 className="font-bold mb-2">Video Display:</h3>
          <div className="bg-black rounded-lg overflow-hidden">
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-64 object-cover"
            />
          </div>
        </div>

        {/* Logs */}
        <div className="bg-gray-100 border rounded-lg p-4">
          <h3 className="font-bold mb-2">Logs:</h3>
          <div className="bg-gray-800 text-green-400 p-3 rounded max-h-64 overflow-y-auto font-mono text-sm">
            {logs.map((log, index) => (
              <div key={index} className="mb-1">
                {log}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default LocalVideoTest;
