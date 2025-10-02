import React, { useState, useEffect } from 'react';

const WebSocketTest: React.FC = () => {
  const [status, setStatus] = useState<string>('Ready to test');
  const [logs, setLogs] = useState<string[]>([]);
  const [websocket, setWebsocket] = useState<WebSocket | null>(null);

  const addLog = (message: string) => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, `[${timestamp}] ${message}`]);
  };

  const testConnection = () => {
    if (websocket && websocket.readyState === WebSocket.OPEN) {
      addLog('WebSocket already connected');
      return;
    }

    const meetingId = '2fef4a6c';
    const userId = 'test-user-' + Math.random().toString(36).substring(2, 15);
    const wsUrl = `ws://localhost:5000/api/webrtc/ws/${meetingId}/${userId}`;
    
    addLog(`Connecting to: ${wsUrl}`);
    setStatus('Connecting...');

    try {
      const ws = new WebSocket(wsUrl);
      setWebsocket(ws);

      ws.onopen = () => {
        addLog('✅ WebSocket connected successfully!');
        setStatus('✅ Connected successfully!');
      };

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          addLog(`📨 Received: ${JSON.stringify(message, null, 2)}`);
        } catch (error) {
          addLog(`📨 Received (raw): ${event.data}`);
        }
      };

      ws.onclose = (event) => {
        addLog(`🔌 WebSocket closed: ${event.code} - ${event.reason}`);
        setStatus('Disconnected');
      };

      ws.onerror = (error) => {
        addLog(`❌ WebSocket error: ${error}`);
        setStatus('❌ Connection failed');
      };

    } catch (error) {
      addLog(`❌ Error creating WebSocket: ${error}`);
      setStatus('❌ Failed to create connection');
    }
  };

  const sendMessage = () => {
    if (!websocket || websocket.readyState !== WebSocket.OPEN) {
      addLog('❌ WebSocket not connected');
      return;
    }

    const message = {
      type: 'join',
      data: {
        name: 'Test User',
        isVideoOn: true,
        isAudioOn: true
      },
      from: 'test-user',
      meetingId: '2fef4a6c'
    };

    addLog(`📤 Sending: ${JSON.stringify(message, null, 2)}`);
    websocket.send(JSON.stringify(message));
  };

  const disconnect = () => {
    if (websocket) {
      websocket.close();
      setWebsocket(null);
      addLog('🔌 Disconnected from WebSocket');
      setStatus('Disconnected');
    }
  };

  useEffect(() => {
    addLog('WebSocket test component loaded');
    return () => {
      if (websocket) {
        websocket.close();
      }
    };
  }, []);

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">🔌 WebSocket Test</h1>
      
      <div className={`p-4 rounded-lg mb-4 ${
        status.includes('✅') ? 'bg-green-100 text-green-800' :
        status.includes('❌') ? 'bg-red-100 text-red-800' :
        'bg-blue-100 text-blue-800'
      }`}>
        {status}
      </div>

      <div className="space-x-2 mb-4">
        <button
          onClick={testConnection}
          className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600"
        >
          Test Connection
        </button>
        <button
          onClick={sendMessage}
          className="bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600"
        >
          Send Message
        </button>
        <button
          onClick={disconnect}
          className="bg-red-500 text-white px-4 py-2 rounded hover:bg-red-600"
        >
          Disconnect
        </button>
      </div>

      <div className="bg-gray-100 border rounded-lg p-4 max-h-96 overflow-y-auto">
        <h3 className="font-bold mb-2">Logs:</h3>
        {logs.map((log, index) => (
          <div key={index} className="text-sm font-mono mb-1">
            {log}
          </div>
        ))}
      </div>
    </div>
  );
};

export default WebSocketTest;
