import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Video, 
  Users, 
  Share2, 
  Copy, 
  ArrowLeft,
  Smartphone,
  Monitor,
  Wifi,
  Shield,
  Zap
} from 'lucide-react';

const VideoCallDemo: React.FC = () => {
  const navigate = useNavigate();
  const [meetingId, setMeetingId] = useState('');
  const [showFeatures, setShowFeatures] = useState(false);

  const generateMeetingId = () => {
    const newId = Math.random().toString(36).substring(2, 15);
    setMeetingId(newId);
  };

  const copyMeetingLink = () => {
    const link = `${window.location.origin}/video-call?meeting=${meetingId}`;
    navigator.clipboard.writeText(link);
    alert('Meeting link copied to clipboard!');
  };

  const startMeeting = () => {
    navigate('/video-call');
  };

  const joinMeeting = () => {
    if (meetingId) {
      navigate(`/video-call?meeting=${meetingId}`);
    }
  };

  const features = [
    {
      icon: <Video className="w-6 h-6" />,
      title: "HD Video & Audio",
      description: "Crystal clear video and audio quality with WebRTC technology"
    },
    {
      icon: <Share2 className="w-6 h-6" />,
      title: "Easy Sharing",
      description: "Generate meeting links and share them instantly with participants"
    },
    {
      icon: <Smartphone className="w-6 h-6" />,
      title: "Mobile Responsive",
      description: "Works perfectly on desktop, tablet, and mobile devices"
    },
    {
      icon: <Shield className="w-6 h-6" />,
      title: "Secure & Private",
      description: "End-to-end encrypted connections for maximum security"
    },
    {
      icon: <Wifi className="w-6 h-6" />,
      title: "Real-time Connection",
      description: "Low latency peer-to-peer connections for smooth communication"
    },
    {
      icon: <Zap className="w-6 h-6" />,
      title: "Instant Join",
      description: "Click a link and join meetings instantly without downloads"
    }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900">
      {/* Header */}
      <div className="bg-black/20 backdrop-blur-sm border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <button
              onClick={() => navigate('/dashboard')}
              className="flex items-center space-x-2 text-white hover:text-blue-300 transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
              <span>Back to Dashboard</span>
            </button>
            
            <div className="flex items-center space-x-2 text-white">
              <Video className="w-6 h-6" />
              <span className="font-semibold">Video Call Demo</span>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Hero Section */}
        <div className="text-center mb-16">
          <h1 className="text-4xl md:text-6xl font-bold text-white mb-6">
            Modern Video Calling
          </h1>
          <p className="text-xl text-white/70 mb-8 max-w-3xl mx-auto">
            Experience the future of video communication with our WebRTC-powered platform. 
            Start or join meetings instantly with just a click.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <button
              onClick={startMeeting}
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-4 px-8 rounded-xl transition-colors duration-200 flex items-center space-x-2 text-lg"
            >
              <Video className="w-5 h-5" />
              <span>Start New Meeting</span>
            </button>
            
            <button
              onClick={() => setShowFeatures(!showFeatures)}
              className="bg-white/20 hover:bg-white/30 text-white font-semibold py-4 px-8 rounded-xl transition-colors duration-200 flex items-center space-x-2 text-lg"
            >
              <Monitor className="w-5 h-5" />
              <span>View Features</span>
            </button>
          </div>
        </div>

        {/* Meeting ID Section */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 mb-12">
          <h2 className="text-2xl font-bold text-white mb-6 text-center">Join Existing Meeting</h2>
          
          <div className="max-w-md mx-auto space-y-4">
            <div className="flex space-x-2">
              <input
                type="text"
                placeholder="Enter Meeting ID"
                value={meetingId}
                onChange={(e) => setMeetingId(e.target.value)}
                className="flex-1 bg-white/20 border border-white/30 rounded-xl px-4 py-3 text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <button
                onClick={generateMeetingId}
                className="bg-green-600 hover:bg-green-700 text-white px-4 py-3 rounded-xl transition-colors duration-200"
                title="Generate random meeting ID"
              >
                <Zap className="w-5 h-5" />
              </button>
            </div>
            
            <button
              onClick={joinMeeting}
              disabled={!meetingId}
              className="w-full bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold py-3 px-6 rounded-xl transition-colors duration-200 flex items-center justify-center space-x-2"
            >
              <Users className="w-5 h-5" />
              <span>Join Meeting</span>
            </button>
            
            {meetingId && (
              <div className="bg-white/10 rounded-xl p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-white/70 text-sm">Meeting ID:</p>
                    <p className="text-white font-mono">{meetingId}</p>
                  </div>
                  <button
                    onClick={copyMeetingLink}
                    className="bg-blue-600 hover:bg-blue-700 text-white p-2 rounded-lg transition-colors duration-200"
                    title="Copy meeting link"
                  >
                    <Copy className="w-4 h-4" />
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Features Section */}
        {showFeatures && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-12">
            {features.map((feature, index) => (
              <div key={index} className="bg-white/10 backdrop-blur-lg rounded-xl p-6 hover:bg-white/15 transition-colors duration-200">
                <div className="text-blue-400 mb-4">
                  {feature.icon}
                </div>
                <h3 className="text-xl font-semibold text-white mb-2">
                  {feature.title}
                </h3>
                <p className="text-white/70">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        )}

        {/* Technical Details */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8">
          <h2 className="text-2xl font-bold text-white mb-6 text-center">Technical Features</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">WebRTC Technology</h3>
              <ul className="space-y-2 text-white/70">
                <li>• Peer-to-peer connections</li>
                <li>• Low latency communication</li>
                <li>• End-to-end encryption</li>
                <li>• No server required for media</li>
                <li>• Cross-platform compatibility</li>
              </ul>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">User Experience</h3>
              <ul className="space-y-2 text-white/70">
                <li>• Responsive design for all devices</li>
                <li>• One-click meeting join</li>
                <li>• Real-time chat during calls</li>
                <li>• Screen sharing capabilities</li>
                <li>• Meeting link generation</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Call to Action */}
        <div className="text-center mt-12">
          <p className="text-white/70 mb-6">
            Ready to experience modern video calling?
          </p>
          <button
            onClick={startMeeting}
            className="bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white font-bold py-4 px-8 rounded-xl transition-all duration-200 transform hover:scale-105"
          >
            Start Your First Meeting
          </button>
        </div>
      </div>
    </div>
  );
};

export default VideoCallDemo;
