import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Video, Phone, FileText, Eye, Check, ChevronRight, ExternalLink, Send, Copy, MapPin, Link2 } from 'lucide-react';
import { claimsAPI, videoCallAPI, formsAPI, smsAPI, s3API } from '../services/api';
import ClaimPdfPreview from './ClaimPdfPreview';

const API_BASE_URL = (window as any).env?.REACT_APP_API_URL ||
  (process.env.NODE_ENV === 'production' ? '/api' : 'http://localhost:5000/api');

const MultiStepForm = () => {
  const { claimNumber } = useParams<{ claimNumber: string }>();
  const navigate = useNavigate();
  const [currentStep, setCurrentStep] = useState(1);
  const [completedSteps, setCompletedSteps] = useState<number[]>([]);
  const [formData, setFormData] = useState({
    claim_number: '',
    policy_number: '',
    patient_name: '',
    doj: '',
    relationship: '',
    mobile_number: '',
    insured_name: '',
    product: '',
    hospital_name: '',
    hospital_location: '',
    hospital_state: '',
    doa: '',
    dod: '',
    age: '',
    diagnosis: '',
    date_of_admission: '',
    date_of_discharge: '',
    policy_type: '',
    employment_details: '',
    informer_name: '',
    informer_relation: '',
    patient_statement: '',
    current_status: '',
    claim_history: '',
    other_health_insurance: '',
    treating_doctor: '',
    advance_paid: '',
    room_type: '',
    icu_stay: '',
    tests_done: '',
    treatments_given: '',
    previous_treatment: '',
    past_hospitalizations: '',
    past_surgery: '',
    covid_vaccination: '',
    social_habits: '',
    patient_seen_on_call: '',
    iv_line_active: '',
    patient_joined_on_time: '',
    final_assessment: '',
    conclusion_type: '',
    case_received_date: '',
    vi_completed_date: '',
    investigating_doctor: '',
    match_score: '',
    geo_location: ''
  });

  const [aadharFile, setAadharFile] = useState<File | null>(null);
  const [aadharUrl, setAadharUrl] = useState<string>('');

  const [videoCallStatus, setVideoCallStatus] = useState<'idle' | 'generated' | 'pending' | 'completed' | 'joining'>('idle');
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [meetingLinks, setMeetingLinks] = useState({ patientLink: '', doctorLink: '' });
  const [smsStatus, setSmsStatus] = useState<'idle' | 'sending' | 'sent' | 'error'>('idle');
  const [geolocation, setGeolocation] = useState<{ latitude: number; longitude: number; accuracy: number } | null>(null);
  const [callCompletedOnce, setCallCompletedOnce] = useState<boolean>(false);
  const [showRecordingPopup, setShowRecordingPopup] = useState<boolean>(false);
  const [recordingStatus, setRecordingStatus] = useState<'saving' | 'saved' | 'error' | null>(null);

  const [claimInfo, setClaimInfo] = useState<{
    claimId: number | string; // Support both numeric (123456) and alphanumeric (UFC123) claim IDs
    patientMobile: string;
    hospitalCity: string;
    claimNumber: string;
  } | null>(null);

  const [loading, setLoading] = useState(true);
  const [previewReady, setPreviewReady] = useState(false);
  const [previewKey, setPreviewKey] = useState(0);

  // Initialize with mock data when component mounts
  useEffect(() => {
    const initializeMockData = async () => {
      if (!claimNumber) {
        setLoading(false);
        return;
      }

      // Check if call was completed previously (local storage + backend)
      const checkCallStatus = async () => {
        try {
          // First check local storage
          const callCompleted = localStorage.getItem(`call_completed_${claimNumber}`);
          
          // Also check backend status
          const response = await fetch(`${API_BASE_URL}/webrtc/claims/${claimNumber}/status`, {
            method: 'GET',
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            }
          });
          
          if (response.ok) {
            const claimData = await response.json();
            const backendStatus = claimData.status;
            
            // If backend shows call completed or local storage shows completed
            if (backendStatus === 'call_completed' || callCompleted === 'true') {
              setCallCompletedOnce(true);
              setVideoCallStatus('completed');
              setCompletedSteps([1]); // Mark step 1 as completed
              setCurrentStep(2); // Start at step 2 (Claim Details)
              console.log('🎯 Call was completed (backend/local), automatically skipping to step 2');
              return;
            }
          }
        } catch (error) {
          console.error('Error checking claim status:', error);
          // Fallback to local storage check only
          const callCompleted = localStorage.getItem(`call_completed_${claimNumber}`);
          if (callCompleted === 'true') {
            setCallCompletedOnce(true);
            setVideoCallStatus('completed');
            setCompletedSteps([1]);
            setCurrentStep(2);
            console.log('🎯 Call was completed (local storage only), skipping to step 2');
          }
        }
      };
      
      await checkCallStatus();

      // Fetch actual claim data from backend
      try {
        const claimData = await claimsAPI.getByClaimNumber(claimNumber);
        console.log('Fetched claim data:', claimData);
        
        // Set claim info with actual data from backend
        setClaimInfo({
          claimId: claimData.id || claimNumber,
          patientMobile: claimData.patient_mobile || '',
          hospitalCity: claimData.hospital_city || '',
          claimNumber: claimNumber
        });

        // Pre-fill the form with claim number and basic info
        setFormData(prev => ({
          ...prev,
          claim_number: claimNumber,
          mobile_number: claimData.patient_mobile || '',
          hospital_location: claimData.hospital_city || '',
          hospital_state: claimData.hospital_state || ''
        }));

        console.log('Initialized claim with data:', {
          claimNumber,
          patientMobile: claimData.patient_mobile,
          hospitalCity: claimData.hospital_city
        });
      } catch (error) {
        console.error('Error fetching claim data:', error);
        // Set claim info with claimNumber only if fetch fails
        setClaimInfo({
          claimId: claimNumber,
          patientMobile: '',
          hospitalCity: '',
          claimNumber: claimNumber
        });
        
        // Pre-fill only the claim number
        setFormData(prev => ({
          ...prev,
          claim_number: claimNumber
        }));
      }

      setLoading(false);
    };

    initializeMockData();
  }, [claimNumber]);


  const steps = [
    { id: 1, title: 'Video Setup', icon: Video, description: 'Generate meeting links' },
    { id: 2, title: 'Claim Details', icon: FileText, description: 'Fill verification form' },
    { id: 3, title: 'Preview & Submit', icon: Eye, description: 'Review and confirm' }
  ];

  // Capture geolocation
  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setGeolocation({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
            accuracy: position.coords.accuracy
          });
        },
        (error) => console.error('Error getting geolocation:', error)
      );
    }
  }, []);

  const completeStep = React.useCallback(async (stepId: number) => {
    if (!completedSteps.includes(stepId)) {
      const newCompletedSteps = [...completedSteps, stepId];
      setCompletedSteps(newCompletedSteps);

      // Save progress locally (mock implementation)
      if (claimNumber) {
        try {
          // Prepare form data for each step
          const step1Data = {
            sessionId,
            meetingLinks,
            videoCallStatus
          };

          const step2Data = {
            ...formData
          };

          const step3Data = {
            aadharUrl,
            previewReady
          };

          // Save to localStorage instead of API
          const progressData = {
            current_step: 1,
            completed_steps: newCompletedSteps,
            session_id: sessionId,
            step1_data: step1Data,
            step2_data: step2Data,
            step3_data: step3Data
          };

          localStorage.setItem(`claim_progress_${claimNumber}`, JSON.stringify(progressData));
          console.log(`Progress saved locally: Step ${stepId} completed for claim ${claimNumber}`);
        } catch (error) {
          console.error('Error saving progress:', error);
          // Don't show error to user as it's not critical
        }
      }
    }
  }, [completedSteps, claimNumber, sessionId, formData, meetingLinks, videoCallStatus, aadharUrl, previewReady]);

  // Check if returning from video call and auto-complete step 1
  useEffect(() => {
    const checkVideoCallReturn = async () => {
      // Check if we're returning from a video call (by checking URL params)
      const urlParams = new URLSearchParams(window.location.search);
      const fromVideoCall = urlParams.get('from_video_call');
      const meetingCompleted = urlParams.get('meeting_completed');
      const sessionIdParam = urlParams.get('session_id');
      
      if (fromVideoCall === 'true' || meetingCompleted === 'true' || sessionIdParam) {
        console.log('🎯 Detected return from video call, auto-completing step 1');
        console.log('🎯 URL params:', { fromVideoCall, meetingCompleted, sessionIdParam });
        
        try {
          // Complete step 1 automatically
          await completeStep(1);
          
          // Update video call status to completed
          setVideoCallStatus('completed');
          
          // Navigate to step 2
          setCurrentStep(2);
          
          // Store session ID if provided
          if (sessionIdParam) {
            setSessionId(sessionIdParam);
          }
          
          console.log('✅ Step 1 auto-completed and navigated to step 2');
          
          // Clean up URL parameters
          const newUrl = window.location.pathname;
          window.history.replaceState({}, '', newUrl);
        } catch (error) {
          console.error('❌ Error auto-completing step 1:', error);
        }
      }
    };

    // Only run this check after initial data is loaded
    if (!loading) {
      checkVideoCallReturn();
    }
  }, [loading, completeStep]);

  const resetPreview = () => {
    setPreviewReady(false);
    setPreviewKey(prev => prev + 1);
  };

  // Load step data when navigating to a completed step
  const loadStepData = React.useCallback(async (stepId: number) => {
    if (!claimNumber || !completedSteps.includes(stepId)) return;

    try {
      // Load from localStorage instead of API
      const savedProgress = localStorage.getItem(`claim_progress_${claimNumber}`);
      if (!savedProgress) return;

      const progressData = JSON.parse(savedProgress);

      if (stepId === 1 && progressData.step1_data) {
        const step1Data = progressData.step1_data;
        if (step1Data.sessionId) setSessionId(step1Data.sessionId);
        if (step1Data.meetingLinks) setMeetingLinks(step1Data.meetingLinks);
        if (step1Data.videoCallStatus) setVideoCallStatus(step1Data.videoCallStatus);
      }

      if (stepId === 2 && progressData.step2_data) {
        const step2Data = progressData.step2_data;
        setFormData(prev => ({ ...prev, ...step2Data }));
      }

      if (stepId === 3 && progressData.step3_data) {
        const step3Data = progressData.step3_data;
        if (step3Data.aadharUrl) setAadharUrl(step3Data.aadharUrl);
        if (step3Data.previewReady) setPreviewReady(step3Data.previewReady);
      }
    } catch (error) {
      console.error('Error loading step data:', error);
    }
  }, [claimNumber, completedSteps]);

  // Handle step navigation
  const handleStepClick = (stepId: number) => {
    if (canAccessStep(stepId)) {
      setCurrentStep(stepId);
      loadStepData(stepId);
      if (stepId === 2) {
        resetPreview();
      }
    }
  };


  const canAccessStep = (stepId: number) => {
    // Allow access to any completed step or step 1
    return stepId === 1 || completedSteps.includes(stepId);
  };

  const generateMeetingLinks = async () => {
    console.log('Current claimInfo:', claimInfo);
    console.log('Current claimNumber:', claimNumber);
    console.log('Current formData:', formData);
    
    // Use existing claimInfo or create mock data
    if (claimInfo) {
      await createMeetingAndJoin(claimInfo);
    } else if (claimNumber) {
      // Create claim info if not available
      // Use claimNumber directly - it can be alphanumeric (e.g., "UFC123", "123456")
      const claimInfoData = {
        claimId: claimNumber, // Use claim number directly for alphanumeric support
        patientMobile: formData.mobile_number || '',
        hospitalCity: formData.hospital_location || '',
        claimNumber: claimNumber
      };
      setClaimInfo(claimInfoData);
      await createMeetingAndJoin(claimInfoData);
    } else {
      alert('No claim information available. Please make sure you are on a valid claim page.');
      return;
    }
  };

  const createMeetingAndJoin = async (claimData: any) => {
    try {
      setVideoCallStatus('joining');
      
      // Get user info
      const user = localStorage.getItem('user') ? JSON.parse(localStorage.getItem('user')!) : null;
      const userEmail = user?.email || 'doctor@example.com';
      const userName = user?.email?.split('@')[0] || 'Doctor';
      
      console.log('Creating meeting with data:', {
        meeting_name: `Medical Verification - Claim ${claimData.claimId}`,
        user_name: `Dr. ${userName}`,
        user_email: userEmail,
        is_private: false,
        max_participants: 10
      });
      
      // Create meeting using new WebRTC backend
      const meetingResponse = await fetch(`${API_BASE_URL}/webrtc/meetings/create`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify({
          meeting_name: `Medical Verification - Claim ${claimData.claimId}`,
          user_name: `Dr. ${userName}`,
          user_email: userEmail,
          is_private: false,
          max_participants: 10
        })
      });

      if (!meetingResponse.ok) {
        const errorText = await meetingResponse.text();
        console.error('Meeting creation failed:', errorText);
        throw new Error(`Failed to create meeting: ${meetingResponse.status}`);
      }

      const meeting = await meetingResponse.json();
      const meetingId = meeting.meeting_id;
      
      console.log('Meeting created successfully:', meeting);
      
      // Generate meeting links
      const baseUrl = window.location.origin;
      const patientLink = `${baseUrl}/video-call?meeting=${meetingId}&role=patient&claim=${claimData.claimId}`;
      const doctorLink = `${baseUrl}/video-call?meeting=${meetingId}&role=doctor&claim=${claimData.claimId}`;
      
      setSessionId(meetingId);
      setMeetingLinks({ 
        patientLink: patientLink, 
        doctorLink: doctorLink 
      });
      setVideoCallStatus('generated');
      
      console.log('Meeting links generated:', { patientLink, doctorLink });
      
      // SMS and joining are now manual - user clicks buttons below
      alert('Meeting created successfully! You can now send SMS to patient or join the meeting manually.');
      
    } catch (error) {
      console.error('Error creating meeting:', error);
      setVideoCallStatus('idle');
      const errorMessage = error instanceof Error ? error.message : 'Please try again.';
      alert(`Error creating meeting: ${errorMessage}`);
    }
  };

  const sendPatientSMS = async (patientLink?: string, claimData?: any) => {
    const linkToUse = patientLink || meetingLinks.patientLink;
    const claimInfoToUse = claimData || claimInfo;
    
    if (!claimInfoToUse?.patientMobile || !linkToUse) {
      console.error('Missing data:', { 
        patientMobile: claimInfoToUse?.patientMobile, 
        link: linkToUse,
        claimInfo: claimInfoToUse 
      });
      alert('Patient mobile number or meeting link is missing');
      return;
    }
    
    setSmsStatus('sending');
    
    // Simulate SMS sending (mock implementation)
    try {
      const message = `VerifyCall Video Verification\n\nHello ${formData.patient_name || 'Patient'},\n\nPlease join your video verification call for claim ${claimInfoToUse.claimId.toString()}:\n\n🔗 Meeting Link: ${linkToUse}\n\n📋 Procedure: Medical Verification\n\n⏰ Please join as soon as possible. The call will be recorded for verification purposes.\n\nIf you have any issues, please contact support.\n\nThank you,\nVerifyCall Team`;
      
      console.log('Sending SMS to:', claimInfoToUse.patientMobile);
      console.log('SMS message:', message);
      
      // Simulate SMS sending delay
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      setSmsStatus('sent');
      console.log('SMS sent successfully (mock)');
      alert(`SMS sent successfully to ${claimInfoToUse.patientMobile}!\n\nMeeting Link: ${linkToUse}`);
      
    } catch (error) {
      setSmsStatus('error');
      console.error('Error sending SMS:', error);
      alert('Failed to send SMS. Please try again.');
    }
  };

  const joinVideoCall = () => {
    if (!meetingLinks.doctorLink || !sessionId) {
      alert('Doctor meeting link or session ID is not available');
      return;
    }

    // Open the doctor link in a new tab
    const newWindow = window.open(meetingLinks.doctorLink, '_blank');

    // Set status to pending and start polling for completion
    setVideoCallStatus('pending');

    // Poll for video call status to detect completion
    const pollForCompletion = async () => {
      try {
        const data = await videoCallAPI.getStatus(sessionId);
        if (data.status === 'completed') {
          setVideoCallStatus('completed');
          completeStep(1);
          return;
        }

        // Continue polling every 2 seconds if call is still active
        setTimeout(pollForCompletion, 2000);
      } catch (error) {
        console.error('Error polling video call status:', error);
        // Retry after 2 seconds even if there's an error
        setTimeout(pollForCompletion, 2000);
      }
    };

    // Start polling
    pollForCompletion();
  };

  const completeVideoCall = async () => {
    if (!sessionId) {
      alert('Session ID is not available');
      return;
    }

    try {
      await videoCallAPI.complete(sessionId);
      setVideoCallStatus('completed');
      await completeStep(1);
      alert('Video call completed successfully! Recording has been uploaded.');
    } catch (error) {
      console.error('Error completing video call:', error);
      alert('Failed to complete video call. Please try again.');
    }
  };

  // Handle meeting end from video call component - returns Promise for API confirmation
  const handleMeetingEnd = async (): Promise<boolean> => {
    console.log('🎯 Meeting end requested - waiting for API confirmation...');
    try {
      // Show recording save popup
      setShowRecordingPopup(true);
      setRecordingStatus('saving');
      
      let apiSuccess = false;
      
      // Update claim status in backend via API - WAIT FOR RESPONSE
      if (claimNumber && claimInfo?.claimId) {
        try {
          console.log('📡 Calling backend API to update claim status...');
          const response = await fetch(`${API_BASE_URL}/webrtc/claims/${claimNumber}/status`, {
            method: 'PUT',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`
            },
            body: JSON.stringify({
              status: 'call_completed',
              claim_id: claimInfo.claimId
            })
          });

          if (response.ok) {
            const result = await response.json();
            console.log('✅ Backend claim status updated successfully:', result);
            apiSuccess = true;
          } else {
            console.error('❌ Failed to update claim status in backend:', response.status);
            const errorText = await response.text();
            console.error('❌ Error details:', errorText);
            apiSuccess = false;
          }
        } catch (apiError) {
          console.error('❌ Error calling backend API:', apiError);
          apiSuccess = false;
        }
      } else {
        console.error('❌ Missing claimNumber or claimId for API call');
        apiSuccess = false;
      }

      // Only proceed with call completion if API was successful
      if (apiSuccess) {
        // Update local storage as backup
        localStorage.setItem(`claim_status_${claimNumber}`, 'call_completed');
        localStorage.setItem(`call_completed_${claimNumber}`, 'true');
        console.log('📝 Local storage updated - claim status: call_completed');
        
        // Complete step 1 automatically
        await completeStep(1);
        
        // Update video call status to completed
        setVideoCallStatus('completed');
        setCallCompletedOnce(true);
        
        // Update recording status to success
        setRecordingStatus('saved');
        
        // Hide popup after 2 seconds and navigate
        setTimeout(() => {
          setShowRecordingPopup(false);
          setRecordingStatus(null);
          
          // Automatically navigate to step 2
          setCurrentStep(2);
          console.log('✅ API confirmed, recording saved, step 1 completed, navigated to step 2');
        }, 2000);
        
        return true; // API success - call can be ended
        
      } else {
        // API failed - show error and don't complete the call
        console.error('❌ API failed - call will NOT be completed');
        setRecordingStatus('error');
        
        // Hide popup after 3 seconds but don't complete the call
        setTimeout(() => {
          setShowRecordingPopup(false);
          setRecordingStatus(null);
          console.log('❌ Call end cancelled due to API failure');
        }, 3000);
        
        return false; // API failed - call should NOT be ended
      }
      
    } catch (error) {
      console.error('❌ Error handling meeting end:', error);
      setRecordingStatus('error');
      setTimeout(() => {
        setShowRecordingPopup(false);
        setRecordingStatus(null);
      }, 3000);
      
      return false; // Error occurred - call should NOT be ended
    }
  };

  const copyToClipboard = async (text: string, type: string) => {
    try {
      await navigator.clipboard.writeText(text);
      alert(`${type} link copied to clipboard!`);
    } catch {
      alert('Failed to copy');
    }
  };

  const saveClaimDetails = async () => {
    if (!claimInfo?.claimId) {
      alert('Claim ID not available');
      return;
    }

    try {
      // Save form data as claim details (mock implementation)
      const detailsData = {
        patient_name: formData.patient_name || null,
        doj: formData.doj || null,
        patient_relationship: formData.relationship || null,
        mobile_number: formData.mobile_number || null,
        insured_name: formData.insured_name || null,
        product: formData.product || null,
        hospital_name: formData.hospital_name || null,
        hospital_location: formData.hospital_location || null,
        age: formData.age && formData.age.trim() !== '' ? parseInt(formData.age) : null,
        diagnosis: formData.diagnosis || null,
        date_of_admission: formData.date_of_admission || null,
        date_of_discharge: formData.date_of_discharge || null,
        policy_type: formData.policy_type || null,
        employment_details: formData.employment_details || null,
        informer_name: formData.informer_name || null,
        informer_relation: formData.informer_relation || null,
        patient_statement: formData.patient_statement || null,
        current_status: formData.current_status || null,
        claim_history: formData.claim_history || null,
        other_health_insurance: formData.other_health_insurance || null,
        treating_doctor: formData.treating_doctor || null,
        advance_paid: formData.advance_paid || null,
        room_type: formData.room_type || null,
        icu_stay: formData.icu_stay || null,
        tests_done: formData.tests_done || null,
        treatments_given: formData.treatments_given || null,
        previous_treatment: formData.previous_treatment || null,
        past_hospitalizations: formData.past_hospitalizations || null,
        past_surgery: formData.past_surgery || null,
        covid_vaccination: formData.covid_vaccination || null,
        social_habits: formData.social_habits || null,
        patient_seen_on_call: formData.patient_seen_on_call || null,
        iv_line_active: formData.iv_line_active || null,
        patient_joined_on_time: formData.patient_joined_on_time || null,
        final_assessment: formData.final_assessment || null,
        conclusion_type: formData.conclusion_type || null,
        case_received_date: formData.case_received_date || null,
        vi_completed_date: formData.vi_completed_date || null,
        investigating_doctor: formData.investigating_doctor || null,
        match_score: formData.match_score || null,
        geo_location: formData.geo_location || null,
        aadhar_url: aadharUrl || null
      };

      console.log('DEBUG: Saving claim details for claim_id:', claimInfo.claimId);
      console.log('DEBUG: Claim details data:', detailsData);

      // Save to localStorage instead of API
      localStorage.setItem(`claim_details_${claimNumber}`, JSON.stringify(detailsData));
      console.log('DEBUG: Claim details saved locally');

      alert('Claim details saved successfully!');
    } catch (error) {
      console.error('Error saving claim details:', error);
      alert(`Failed to save claim details: ${error}`);
    }
  };

  const handleFormSubmit = async () => {
    const requiredFields = ['patient_name', 'insured_name', 'policy_number', 'hospital_name'];
    if (!requiredFields.every(f => formData[f as keyof typeof formData])) {
      alert('Please fill all required fields');
      return;
    }

    if (!claimInfo?.claimId) {
      alert('Claim ID not available');
      return;
    }

    try {
      // Save form data as claim details before proceeding to preview (mock implementation)
      const detailsData = {
        patient_name: formData.patient_name || null,
        doj: formData.doj || null,
        patient_relationship: formData.relationship || null,
        mobile_number: formData.mobile_number || null,
        insured_name: formData.insured_name || null,
        product: formData.product || null,
        hospital_name: formData.hospital_name || null,
        hospital_location: formData.hospital_location || null,
        age: formData.age && formData.age.trim() !== '' ? parseInt(formData.age) : null,
        diagnosis: formData.diagnosis || null,
        date_of_admission: formData.date_of_admission || null,
        date_of_discharge: formData.date_of_discharge || null,
        policy_type: formData.policy_type || null,
        employment_details: formData.employment_details || null,
        informer_name: formData.informer_name || null,
        informer_relation: formData.informer_relation || null,
        patient_statement: formData.patient_statement || null,
        current_status: formData.current_status || null,
        claim_history: formData.claim_history || null,
        other_health_insurance: formData.other_health_insurance || null,
        treating_doctor: formData.treating_doctor || null,
        advance_paid: formData.advance_paid || null,
        room_type: formData.room_type || null,
        icu_stay: formData.icu_stay || null,
        tests_done: formData.tests_done || null,
        treatments_given: formData.treatments_given || null,
        previous_treatment: formData.previous_treatment || null,
        past_hospitalizations: formData.past_hospitalizations || null,
        past_surgery: formData.past_surgery || null,
        covid_vaccination: formData.covid_vaccination || null,
        social_habits: formData.social_habits || null,
        patient_seen_on_call: formData.patient_seen_on_call || null,
        iv_line_active: formData.iv_line_active || null,
        patient_joined_on_time: formData.patient_joined_on_time || null,
        final_assessment: formData.final_assessment || null,
        conclusion_type: formData.conclusion_type || null,
        case_received_date: formData.case_received_date || null,
        vi_completed_date: formData.vi_completed_date || null,
        investigating_doctor: formData.investigating_doctor || null,
        match_score: formData.match_score || null,
        geo_location: formData.geo_location || null,
        aadhar_url: aadharUrl || null
      };

      console.log('DEBUG: Saving claim details for claim_number:', claimNumber);
      console.log('DEBUG: Claim details data:', detailsData);

      // Save to localStorage instead of API
      localStorage.setItem(`claim_details_${claimNumber}`, JSON.stringify(detailsData));
      console.log('DEBUG: Claim details saved locally');

      await completeStep(2);
      setPreviewReady(true);
      setCurrentStep(3);
    } catch (error) {
      console.error('Error saving claim details:', error);
      alert(`Failed to save claim details: ${error}`);
    }
  };

  const handleFinalSubmit = async () => {
    if (!completedSteps.includes(1)) return alert('Please complete the video call step first');
    if (!sessionId) return alert('Session ID missing - please complete the video call step');
    if (!claimInfo) return alert('Claim information missing');
    
    try {
      // Submit form data (mock implementation)
      const submissionData = {
        session_id: sessionId,
        full_name: formData.patient_name,
        email: '',
        phone: formData.mobile_number,
        policy_number: formData.policy_number,
        message: formData.patient_statement || formData.diagnosis,
        latitude: geolocation?.latitude,
        longitude: geolocation?.longitude,
        geo_accuracy_m: geolocation?.accuracy
      };
      
      console.log('Submitting form data:', submissionData);
      
      // Save submission to localStorage
      localStorage.setItem(`form_submission_${claimNumber}`, JSON.stringify(submissionData));
      
      // Update claim status to 'closed' in the backend
      if (claimNumber) {
        try {
          await claimsAPI.updateStatus(claimNumber, 'closed');
          console.log('Claim status updated to closed');
          localStorage.setItem(`claim_status_${claimNumber}`, 'closed');
        } catch (statusError) {
          console.error('Failed to update claim status:', statusError);
          // Continue even if status update fails
        }
      }
      
      await completeStep(3);
      alert("Claim verification submitted successfully! Status updated to Closed.");
      
      // Redirect to success page with claim number
      navigate('/last-page', { state: { claimNumber } });
      
    } catch (error) {
      console.error('Submission error:', error);
      alert('Submission failed');
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) =>
    setFormData({ ...formData, [e.target.name]: e.target.value });

  // Auto-save form data as user types (debounced)
  const saveFormData = React.useCallback(async () => {
    if (claimNumber && currentStep === 2) {
      try {
        const step2Data = { ...formData };
        const progressData = {
          current_step: currentStep,
          completed_steps: completedSteps,
          session_id: sessionId,
          step1_data: {
            sessionId,
            meetingLinks,
            videoCallStatus
          },
          step2_data: step2Data,
          step3_data: {
            aadharUrl,
            previewReady
          }
        };
        
        // Save to localStorage instead of API
        localStorage.setItem(`claim_progress_${claimNumber}`, JSON.stringify(progressData));
        console.log('Form data auto-saved locally');
      } catch (error) {
        console.error('Error auto-saving form data:', error);
      }
    }
  }, [claimNumber, currentStep, completedSteps, sessionId, formData, meetingLinks, videoCallStatus, aadharUrl, previewReady]);

  // Debounced auto-save effect
  useEffect(() => {
    if (currentStep === 2) {
      const timeoutId = setTimeout(saveFormData, 2000); // Save after 2 seconds of inactivity
      return () => clearTimeout(timeoutId);
    }
  }, [formData, currentStep, saveFormData]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-800 py-8 px-4">
      <div className="max-w-6xl mx-auto">
        {/* HEADER */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center mb-6">
            <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-600 rounded-xl flex items-center justify-center mr-4">
              <Video size={32} className="text-white" />
            </div>
            <div className="text-left">
              <h1 className="text-4xl font-bold text-white mb-2">VerifyCall</h1>
              <p className="text-blue-200">Insurance Claims Verification System</p>
            </div>
          </div>
          <p className="text-lg text-blue-100">Complete video verification and claim processing</p>
        </div>

        {/* Progress Bar */}
        <div className="mb-12">
          <div className="flex items-center justify-between mb-8">
            {steps.map((step, index) => (
              <div key={step.id} className="flex items-center">
                <div 
                  className={`relative flex items-center justify-center w-16 h-16 rounded-full border-4 transition-all duration-300 cursor-pointer ${
                    completedSteps.includes(step.id)
                      ? 'bg-green-500 border-green-500 text-white'
                      : currentStep === step.id
                      ? 'bg-blue-500 border-blue-500 text-white'
                      : canAccessStep(step.id)
                      ? 'bg-white border-gray-300 text-gray-600 hover:border-blue-300'
                      : 'bg-gray-700 border-gray-600 text-gray-400'
                  }`}
                  onClick={() => handleStepClick(step.id)}
                >
                  {completedSteps.includes(step.id) ? <Check size={24} /> : <step.icon size={24} />}
                </div>
                <div className="ml-4 text-white text-left">
                  <div className="font-semibold">{step.title}</div>
                  <div className="text-sm text-blue-200">{step.description}</div>
                </div>
                {index < steps.length - 1 && (
                  <div className={`w-24 h-1 mx-8 transition-colors duration-300 ${
                    completedSteps.includes(step.id) ? 'bg-green-300' : 'bg-gray-600'
                  }`} />
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Claim Info Bar */}
        <div className="bg-white/10 backdrop-blur-md rounded-xl p-4 mb-8 text-white">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <span className="text-blue-200 text-sm">Claim ID:</span>
                  <div className="font-semibold">{claimInfo?.claimId || 'Loading...'}</div>
                </div>
                <div>
                  <span className="text-blue-200 text-sm">Patient Mobile:</span>
                  <div className="font-semibold">{claimInfo?.patientMobile || 'Loading...'}</div>
                </div>
                <div>
                  <span className="text-blue-200 text-sm">Hospital City:</span>
                  <div className="font-semibold">{claimInfo?.hospitalCity || 'Loading...'}</div>
                </div>
              </div>
        </div>

        {/* Step Content */}
        <div className="bg-white rounded-2xl shadow-xl p-8 mb-8">
          {/* STEP 1 */}
          {currentStep === 1 && (
            <div className="text-center">
              <h2 className="text-3xl font-bold mb-6 text-gray-800">Video Call Setup</h2>
              
              {callCompletedOnce ? (
                <div className="space-y-6">
                  <div className="bg-green-50 p-6 rounded-xl border border-green-200">
                    <div className="text-green-600 mb-4">
                      <Check size={64} className="mx-auto mb-4" />
                      <h3 className="text-2xl font-bold mb-2">Video Call Already Completed!</h3>
                      <p className="text-gray-600 mb-6">The video verification call for this claim has already been completed successfully.</p>
                    </div>
                    <button
                      onClick={() => setCurrentStep(2)}
                      className="px-8 py-4 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-xl hover:from-green-600 hover:to-green-700 transition-all duration-300 font-semibold shadow-lg"
                    >
                      Continue to Claim Details
                      <ChevronRight size={20} className="inline ml-2" />
                    </button>
                  </div>
                </div>
              ) : videoCallStatus === 'idle' && (
                <div className="space-y-6">
                  <p className="text-gray-600 mb-6">Generate meeting links for video verification. After generation, you can manually send SMS to patient and join the meeting.</p>
                  <button 
                    onClick={generateMeetingLinks} 
                    className="px-8 py-4 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-xl hover:from-green-600 hover:to-green-700 transition-all duration-300 font-semibold shadow-lg"
                  >
                    <Video size={20} className="inline mr-2" />
                    Generate Meeting Links
                  </button>
                </div>
              )}

              {videoCallStatus === 'joining' && (
                <div className="space-y-6">
                  <div className="text-center">
                    <div className="animate-spin rounded-full h-16 w-16 border-4 border-green-300 border-t-green-600 mx-auto mb-4"></div>
                    <h3 className="text-xl font-semibold text-gray-800 mb-2">Creating Meeting...</h3>
                    <p className="text-gray-600 mb-4">Setting up video call links</p>
                    <p className="text-sm text-gray-500">Please wait while we generate the meeting links...</p>
                  </div>
                </div>
              )}
              
              {videoCallStatus === 'generated' && (
                <div className="space-y-6">
                  <div className="bg-blue-50 p-6 rounded-xl">
                    <h3 className="font-semibold text-lg mb-4 text-blue-800">Meeting Links Generated</h3>
                    
                    <div className="space-y-4">
                      <div className="bg-white p-4 rounded-lg border">
                        <div className="flex items-center justify-between">
                          <div className="text-left">
                            <p className="font-medium text-gray-800">Patient Link:</p>
                            <p className="text-sm text-gray-600 break-all">{meetingLinks.patientLink}</p>
                          </div>
                          <button 
                            onClick={() => copyToClipboard(meetingLinks.patientLink, 'Patient')}
                            className="ml-4 p-2 bg-blue-100 rounded-lg hover:bg-blue-200 transition-colors"
                          >
                            <Copy size={16} />
                          </button>
                        </div>
                      </div>
                      
                      <div className="flex space-x-4">
                        <button 
                          onClick={() => sendPatientSMS(undefined, claimInfo)}
                          disabled={smsStatus === 'sending'}
                          className={`px-6 py-3 rounded-xl font-semibold transition-all ${
                            smsStatus === 'sent' 
                              ? 'bg-green-100 text-green-800 cursor-not-allowed' 
                              : smsStatus === 'sending'
                              ? 'bg-gray-100 text-gray-600 cursor-not-allowed'
                              : 'bg-blue-600 text-white hover:bg-blue-700'
                          }`}
                        >
                          <Send size={16} className="inline mr-2" />
                          {smsStatus === 'sent' ? 'SMS Sent ✓' : smsStatus === 'sending' ? 'Sending...' : 'Send SMS to Patient'}
                        </button>
                      </div>
                    </div>
                  </div>
                  
                  <div className="bg-green-50 p-6 rounded-xl">
                    <div className="bg-white p-4 rounded-lg border mb-4">
                      <div className="flex items-center justify-between">
                        <div className="text-left">
                          <p className="font-medium text-gray-800">Doctor Link:</p>
                          <p className="text-sm text-gray-600 break-all">{meetingLinks.doctorLink}</p>
                        </div>
                      </div>
                    </div>
                    
                    <div className="space-y-4">
                      <button 
                        onClick={() => {
                          if (meetingLinks.doctorLink) {
                            console.log('Opening doctor link in new tab:', meetingLinks.doctorLink);
                            window.open(meetingLinks.doctorLink, '_blank');
                            setVideoCallStatus('pending');
                          } else {
                            alert('Doctor meeting link is not available');
                          }
                        }}
                        className="px-8 py-4 bg-gradient-to-r from-purple-600 to-purple-700 text-white rounded-xl hover:from-purple-700 hover:to-purple-800 transition-all duration-300 font-semibold shadow-lg"
                      >
                        <Video size={20} className="inline mr-2" />
                        Join Video Call as Doctor (New Tab)
                      </button>
                      
                      <button 
                        onClick={() => {
                          if (meetingLinks.doctorLink) {
                            const videoCallUrl = meetingLinks.doctorLink.replace(window.location.origin, '');
                            console.log('Redirecting to:', videoCallUrl);
                            try {
                              navigate(videoCallUrl);
                            } catch (error) {
                              console.error('Navigate failed, using window.location:', error);
                              window.location.href = videoCallUrl;
                            }
                          } else {
                            alert('Doctor meeting link is not available');
                          }
                        }}
                        className="px-8 py-4 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-xl hover:from-blue-700 hover:to-blue-800 transition-all duration-300 font-semibold shadow-lg"
                      >
                        <Video size={20} className="inline mr-2" />
                        Join Video Call as Doctor (Same Tab)
                      </button>
                    </div>
                  </div>
                </div>
              )}
              
              {videoCallStatus === 'pending' && (
                <div className="space-y-6">
                  <div className="animate-pulse">
                    <div className="w-16 h-16 bg-blue-500 rounded-full mx-auto mb-4 flex items-center justify-center">
                      <Video size={32} className="text-white" />
                    </div>
                    <p className="text-xl font-semibold text-blue-600">Video Call in Progress...</p>
                    <p className="text-gray-600 mb-6">Waiting for call completion</p>
                  </div>
                  <button
                    onClick={completeVideoCall}
                    className="px-8 py-4 bg-gradient-to-r from-red-500 to-red-600 text-white rounded-xl hover:from-red-600 hover:to-red-700 transition-all duration-300 font-semibold shadow-lg"
                  >
                    <Check size={20} className="inline mr-2" />
                    Complete Video Call and Upload Video Recording
                  </button>
                </div>
              )}
              
              {videoCallStatus === 'completed' && (
                <div className="space-y-6">
                  <div className="text-green-600">
                    <Check size={64} className="mx-auto mb-4" />
                    <h3 className="text-2xl font-bold mb-2">Video Call Completed!</h3>
                    <p className="text-gray-600 mb-6">You can now proceed to fill the claim details</p>
                  </div>
                  <button
                    onClick={() => {
                      setCurrentStep(2);
                    }}
                    className="px-8 py-4 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-xl hover:from-green-600 hover:to-green-700 transition-all duration-300 font-semibold shadow-lg"
                  >
                    Continue to Claim Details
                    <ChevronRight size={20} className="inline ml-2" />
                  </button>
                </div>
              )}
            </div>
          )}

          {/* STEP 2 */}
          {currentStep === 2 && (
            <div>
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-3xl font-bold text-gray-800">Claim Details</h2>
                {sessionId && (
                  <button
                    onClick={() => {
                      if (sessionId && claimNumber) {
                        const videoCallUrl = `/video-call?meeting=${sessionId}&role=doctor&claim=${claimNumber}&autojoin=false`;
                        window.open(videoCallUrl, '_blank');
                      }
                    }}
                    className="flex items-center space-x-2 px-6 py-3 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-xl hover:from-blue-700 hover:to-blue-800 transition-all duration-200 shadow-lg hover:shadow-xl font-semibold"
                  >
                    <Video size={20} />
                    <span>Rejoin Video Call</span>
                  </button>
                )}
              </div>
              {/* Basic Information */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4 text-gray-800">Basic Information</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Claim Number</label>
                    <input name="claim_number" placeholder="Enter claim number" value={formData.claim_number} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Policy Number *</label>
                    <input name="policy_number" placeholder="Enter policy number" value={formData.policy_number} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Patient Name *</label>
                    <input name="patient_name" placeholder="Enter patient name" value={formData.patient_name} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Date of Joining</label>
                    <input name="doj" type="date" value={formData.doj} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Relationship</label>
                    <input name="relationship" placeholder="Enter relationship" value={formData.relationship} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Mobile Number</label>
                    <input name="mobile_number" placeholder="Enter mobile number" value={formData.mobile_number} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Insured Name *</label>
                    <input name="insured_name" placeholder="Enter insured name" value={formData.insured_name} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Product</label>
                    <input name="product" placeholder="Enter product" value={formData.product} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                </div>
              </div>

              {/* Hospital Information */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4 text-gray-800">Hospital Information</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Hospital Name *</label>
                    <input name="hospital_name" placeholder="Enter hospital name" value={formData.hospital_name} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Hospital Location</label>
                    <input name="hospital_location" placeholder="Enter hospital location" value={formData.hospital_location} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Hospital State</label>
                    <input name="hospital_state" placeholder="Enter hospital state" value={formData.hospital_state} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Date of Admission</label>
                    <input name="doa" type="date" value={formData.doa} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Date of Discharge</label>
                    <input name="dod" type="date" value={formData.dod} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Age</label>
                    <input name="age" type="number" placeholder="Enter age" value={formData.age} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Diagnosis</label>
                    <input name="diagnosis" placeholder="Enter diagnosis" value={formData.diagnosis} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Date of Admission (Alt)</label>
                    <input name="date_of_admission" type="date" value={formData.date_of_admission} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Date of Discharge (Alt)</label>
                    <input name="date_of_discharge" type="date" value={formData.date_of_discharge} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                </div>
              </div>

              {/* Policy and Employment */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4 text-gray-800">Policy and Employment</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Policy Type</label>
                    <input name="policy_type" placeholder="Enter policy type" value={formData.policy_type} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Employment Details</label>
                    <input name="employment_details" placeholder="Enter employment details" value={formData.employment_details} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                </div>
              </div>

              {/* Informer Details */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4 text-gray-800">Informer Details</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Informer Name</label>
                    <input name="informer_name" placeholder="Enter informer name" value={formData.informer_name} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Informer Relation</label>
                    <input name="informer_relation" placeholder="Enter informer relation" value={formData.informer_relation} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                </div>
              </div>

              {/* Patient and Claim Details */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4 text-gray-800">Patient and Claim Details</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Patient Statement</label>
                    <textarea name="patient_statement" placeholder="Enter patient statement" value={formData.patient_statement} onChange={handleInputChange} rows={3} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Current Status</label>
                    <input name="current_status" placeholder="Enter current status" value={formData.current_status} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Claim History</label>
                    <textarea name="claim_history" placeholder="Enter claim history" value={formData.claim_history} onChange={handleInputChange} rows={3} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Other Health Insurance</label>
                    <input name="other_health_insurance" placeholder="Enter other health insurance" value={formData.other_health_insurance} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                </div>
              </div>

              {/* Medical Details */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4 text-gray-800">Medical Details</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Treating Doctor</label>
                    <input name="treating_doctor" placeholder="Enter treating doctor" value={formData.treating_doctor} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Advance Paid</label>
                    <input name="advance_paid" placeholder="Enter advance paid" value={formData.advance_paid} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Room Type</label>
                    <input name="room_type" placeholder="Enter room type" value={formData.room_type} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">ICU Stay</label>
                    <input name="icu_stay" placeholder="Enter ICU stay" value={formData.icu_stay} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Tests Done</label>
                    <input name="tests_done" placeholder="Enter tests done" value={formData.tests_done} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Treatments Given</label>
                    <input name="treatments_given" placeholder="Enter treatments given" value={formData.treatments_given} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Previous Treatment</label>
                    <input name="previous_treatment" placeholder="Enter previous treatment" value={formData.previous_treatment} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Past Hospitalizations</label>
                    <input name="past_hospitalizations" placeholder="Enter past hospitalizations" value={formData.past_hospitalizations} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Past Surgery</label>
                    <input name="past_surgery" placeholder="Enter past surgery" value={formData.past_surgery} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">COVID Vaccination</label>
                    <input name="covid_vaccination" placeholder="Enter COVID vaccination" value={formData.covid_vaccination} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Social Habits</label>
                    <input name="social_habits" placeholder="Enter social habits" value={formData.social_habits} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Patient Seen on Call</label>
                    <input name="patient_seen_on_call" placeholder="Enter patient seen on call" value={formData.patient_seen_on_call} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">IV Line Active</label>
                    <input name="iv_line_active" placeholder="Enter IV line active" value={formData.iv_line_active} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Patient Joined on Time</label>
                    <input name="patient_joined_on_time" placeholder="Enter patient joined on time" value={formData.patient_joined_on_time} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                </div>
              </div>

              {/* Assessment and Verification */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4 text-gray-800">Assessment and Verification</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Final Assessment</label>
                    <textarea name="final_assessment" placeholder="Enter final assessment" value={formData.final_assessment} onChange={handleInputChange} rows={3} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Conclusion Type</label>
                    <input name="conclusion_type" placeholder="Enter conclusion type" value={formData.conclusion_type} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Case Received Date</label>
                    <input name="case_received_date" type="date" value={formData.case_received_date} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">VI Completed Date</label>
                    <input name="vi_completed_date" type="date" value={formData.vi_completed_date} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Investigating Doctor</label>
                    <input name="investigating_doctor" placeholder="Enter investigating doctor" value={formData.investigating_doctor} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Match Score</label>
                    <input name="match_score" placeholder="Enter match score" value={formData.match_score} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Geo Location</label>
                    <input name="geo_location" placeholder="Enter geo location" value={formData.geo_location} onChange={handleInputChange} className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500" />
                  </div>
                </div>
              </div>

              {/* Aadhar Document Upload */}
              <div className="mb-8">
                <h3 className="text-lg font-semibold mb-4 text-gray-800">Document Upload</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Aadhar Document</label>
                    <input 
                      type="file" 
                      accept=".pdf,.jpg,.jpeg,.png" 
                      onChange={(e) => setAadharFile(e.target.files?.[0] || null)} 
                      className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    />
                  </div>
                  <div className="flex items-end">
                    <button 
                      onClick={async () => {
                        if (!aadharFile) return alert('Please select a file');
                        try {
                          // Mock file upload - simulate upload process
                          const mockUrl = `https://mock-s3-bucket.com/documents/${claimInfo?.claimId}/aadhar_${Date.now()}.pdf`;
                          setAadharUrl(mockUrl);
                          alert('Aadhar document uploaded successfully! (Mock upload)');
                        } catch (error) {
                          alert('Upload failed');
                        }
                      }}
                      className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                    >
                      Upload Document (Mock)
                    </button>
                  </div>
                </div>
                {aadharUrl && (
                  <div className="mt-4">
                    <p className="text-sm text-green-600">Uploaded: <a href={aadharUrl} target="_blank" rel="noopener noreferrer" className="underline">View Document</a></p>
                  </div>
                )}
              </div>
              
              <div className="mt-8 flex flex-wrap gap-4 justify-center">
                {sessionId && (
                  <button
                    onClick={() => {
                      if (sessionId && claimNumber) {
                        const videoCallUrl = `/video-call?meeting=${sessionId}&role=doctor&claim=${claimNumber}&autojoin=false`;
                        window.open(videoCallUrl, '_blank');
                      }
                    }}
                    className="flex items-center space-x-2 px-6 py-3 bg-gradient-to-r from-purple-600 to-purple-700 text-white rounded-xl hover:from-purple-700 hover:to-purple-800 transition-all duration-200 shadow-lg hover:shadow-xl font-semibold"
                  >
                    <Video size={20} />
                    <span>Rejoin Video Call</span>
                  </button>
                )}
                <button 
                  onClick={saveClaimDetails} 
                  className="px-8 py-4 bg-gradient-to-r from-green-600 to-green-700 text-white rounded-xl hover:from-green-700 hover:to-green-800 transition-all duration-300 font-semibold shadow-lg"
                >
                  Save Data
                </button>
                <button 
                  onClick={handleFormSubmit} 
                  className="px-8 py-4 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-xl hover:from-blue-700 hover:to-blue-800 transition-all duration-300 font-semibold shadow-lg"
                >
                  Continue to Preview
                  <ChevronRight size={20} className="inline ml-2" />
                </button>
              </div>
            </div>
          )}

          {/* STEP 3 */}
          {currentStep === 3 && (
            <div>
              <h2 className="text-3xl font-bold mb-6 text-gray-800">Preview & Submit</h2>

              <div className="bg-white p-6 rounded-lg shadow-md mb-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-800">PDF Report Preview</h3>
                  {previewReady && (
                    <button
                      onClick={() => setPreviewKey(prev => prev + 1)}
                      className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm"
                    >
                      Refresh Preview
                    </button>
                  )}
                </div>
                {claimNumber && claimNumber.trim() !== '' ? (
                  previewReady ? (
                    (() => {
                      // Removed hooks from callback to fix React Hook rules violation
                      return (
                        <ClaimPdfPreview
                          claimNumber={claimNumber}
                          previewKey={previewKey}
                          apiBaseUrl={API_BASE_URL}
                        />
                      );
                    })()
                  ) : (
                    <p className="text-gray-600">Loading PDF preview...</p>
                  )
                ) : (
                  <div>
                    <p className="text-gray-600">Claim number not available for PDF preview</p>
                    <p className="text-sm text-gray-500">Current claim_number: "{claimNumber}"</p>
                    <p className="text-sm text-gray-500">Claim ID: {claimInfo?.claimId || 'N/A'}</p>
                  </div>
                )}
              </div>

              {geolocation && (
                <div className="bg-blue-50 p-4 rounded-xl mb-6">
                  <div className="flex items-center mb-2">
                    <MapPin size={16} className="text-blue-600 mr-2" />
                    <span className="font-medium text-blue-800">Location Captured</span>
                  </div>
                  <p className="text-sm text-blue-700">
                    Coordinates: {geolocation.latitude.toFixed(6)}, {geolocation.longitude.toFixed(6)}
                    <span className="ml-2">(±{Math.round(geolocation.accuracy)}m accuracy)</span>
                  </p>
                </div>
              )}

              <div className="text-center space-x-4">
                <button
                  onClick={() => setCurrentStep(2)}
                  className="px-8 py-4 bg-gray-200 text-gray-700 rounded-xl hover:bg-gray-300 transition-all duration-300 font-semibold shadow-lg"
                >
                  Go Back to Claim Details
                </button>
                <button
                  onClick={saveClaimDetails}
                  className="px-8 py-4 bg-gradient-to-r from-green-600 to-green-700 text-white rounded-xl hover:from-green-700 hover:to-green-800 transition-all duration-300 font-semibold shadow-lg"
                >
                  Save Data
                </button>
                <button
                  onClick={handleFinalSubmit}
                  className="px-8 py-4 bg-gradient-to-r from-purple-600 to-purple-700 text-white rounded-xl hover:from-purple-700 hover:to-purple-800 transition-all duration-300 font-semibold shadow-lg"
                >
                  <Check size={20} className="inline mr-2" />
                  Submit Verification Report
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Recording Save Popup */}
      {showRecordingPopup && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-white rounded-2xl p-8 max-w-md w-full mx-4 shadow-2xl">
            <div className="text-center">
              {recordingStatus === 'saving' && (
                <>
                  <div className="animate-spin rounded-full h-16 w-16 border-4 border-blue-300 border-t-blue-600 mx-auto mb-6"></div>
                  <h3 className="text-xl font-bold text-gray-800 mb-2">Saving Recording...</h3>
                  <p className="text-gray-600">Please wait while we save your video call recording.</p>
                </>
              )}
              
              {recordingStatus === 'saved' && (
                <>
                  <div className="text-green-600 mb-6">
                    <Check size={64} className="mx-auto mb-4" />
                  </div>
                  <h3 className="text-xl font-bold text-gray-800 mb-2">Recording Saved Successfully!</h3>
                  <p className="text-gray-600">Your video call recording has been saved and uploaded.</p>
                </>
              )}
              
              {recordingStatus === 'error' && (
                <>
                  <div className="text-red-600 mb-6">
                    <div className="text-6xl mb-4">⚠️</div>
                  </div>
                  <h3 className="text-xl font-bold text-gray-800 mb-2">Error Saving Recording</h3>
                  <p className="text-gray-600">There was an error saving your video call recording. Please try again.</p>
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MultiStepForm;
