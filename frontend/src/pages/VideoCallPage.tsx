import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import UnifiedVideoCall from '../components/UnifiedVideoCall';
import { useAuth } from '../contexts/AuthContext';

const VideoCallPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { user } = useAuth();
  const [participantName, setParticipantName] = useState('');
  const [detectedRole, setDetectedRole] = useState<string>('');

  const meetingId = searchParams.get('meeting');
  const urlRole = searchParams.get('role');
  const claimId = searchParams.get('claim');
  const autojoin = false; // Auto-join disabled

  useEffect(() => {
    // Auto-detect role based on login status and URL parameters
    let finalRole = urlRole;
    
    if (!finalRole) {
      // If no role specified in URL, auto-detect based on login status
      if (user?.email) {
        // User is logged in → Doctor
        finalRole = 'doctor';
      } else {
        // User is not logged in → Patient
        finalRole = 'patient';
      }
    } else if (finalRole === 'doctor' && !user?.email) {
      // If URL says doctor but user is not logged in, treat as patient
      finalRole = 'patient';
    }
    
    setDetectedRole(finalRole);
    
    // Set participant name based on detected role
    if (finalRole === 'doctor') {
      if (user?.email) {
        setParticipantName(`Dr. ${user.email.split('@')[0]}`);
      } else {
        setParticipantName('Doctor');
      }
    } else if (finalRole === 'patient') {
      setParticipantName('Patient');
    } else {
      if (user?.email) {
        setParticipantName(user.email.split('@')[0]);
      } else {
        setParticipantName('Guest User');
      }
    }
    
    console.log('VideoCallPage - User logged in:', !!user?.email);
    console.log('VideoCallPage - URL role:', urlRole);
    console.log('VideoCallPage - Detected role:', finalRole);
    console.log('VideoCallPage - Participant name:', participantName);
  }, [user, urlRole]);

  const handleMeetingEnd = async (): Promise<boolean> => {
    console.log('🎯 VideoCallPage: Meeting ended');
    
    // Navigate back based on context and login status
    if (claimId && user?.email) {
      // If this was a claim-related meeting and user is logged in, go back to the claim form
      console.log('🎯 Navigating back to multi-step form with claim ID:', claimId);
      
      // Add URL parameters to indicate return from video call
      const params = new URLSearchParams({
        from_video_call: 'true',
        session_id: meetingId || '',
        meeting_completed: 'true'
      });
      
      navigate(`/multi-step-form/${claimId}?${params.toString()}`);
      return true; // Navigation successful
    } else if (user?.email) {
      // If user is logged in, go to dashboard
      console.log('🎯 Navigating to dashboard');
      navigate('/dashboard');
      return true; // Navigation successful
    } else {
      // If user is not logged in, go to home page
      console.log('🎯 Navigating to home page');
      navigate('/');
      return true; // Navigation successful
    }
  };

  return (
    <div className="min-h-screen">
      <UnifiedVideoCall
        onMeetingEnd={handleMeetingEnd}
        initialMeetingId={meetingId || undefined}
        participantName={participantName}
        userRole={detectedRole}
        isLoggedIn={!!user?.email}
        claimId={claimId || undefined}
        autoJoin={autojoin}
      />
    </div>
  );
};

export default VideoCallPage;
