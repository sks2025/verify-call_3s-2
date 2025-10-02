import React, { useState, useEffect } from 'react';
import AdvancedVideoCall from './AdvancedVideoCall';
import MobileVideoCall from './MobileVideoCall';

interface UnifiedVideoCallProps {
  onMeetingEnd?: () => Promise<boolean>;
  initialMeetingId?: string;
  participantName?: string;
  userRole?: string;
  isLoggedIn?: boolean;
  claimId?: number | string; // Can be numeric ID or alphanumeric claim number
  autoJoin?: boolean;
}

const UnifiedVideoCall: React.FC<UnifiedVideoCallProps> = (props) => {
  const [isMobile, setIsMobile] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const checkDevice = () => {
      const userAgent = navigator.userAgent.toLowerCase();
      const isMobileDevice = /android|webos|iphone|ipad|ipod|blackberry|iemobile|opera mini/i.test(userAgent);
      const isSmallScreen = window.innerWidth <= 768;
      
      setIsMobile(isMobileDevice || isSmallScreen);
      setIsLoading(false);
    };

    checkDevice();
    
    const handleResize = () => {
      checkDevice();
    };

    window.addEventListener('resize', handleResize);
    
    return () => {
      window.removeEventListener('resize', handleResize);
    };
  }, []);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-900 via-purple-900 to-indigo-900 flex items-center justify-center">
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-white/30 border-t-white mx-auto mb-4"></div>
          <p className="text-white/70">Loading video call...</p>
        </div>
      </div>
    );
  }

  return isMobile ? (
    <MobileVideoCall {...props} />
  ) : (
    <AdvancedVideoCall {...props} />
  );
};

export default UnifiedVideoCall;
