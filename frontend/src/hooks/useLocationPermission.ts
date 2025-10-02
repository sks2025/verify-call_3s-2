import { useState, useEffect, useCallback } from 'react';

export type LocationPermissionState = 'unknown' | 'granted' | 'denied' | 'prompt';

interface LocationPermissionHook {
  permissionState: LocationPermissionState;
  isPopupVisible: boolean;
  showPermissionPopup: () => void;
  hidePermissionPopup: () => void;
  requestPermission: () => Promise<boolean>;
  checkPermission: () => Promise<LocationPermissionState>;
}

export const useLocationPermission = (): LocationPermissionHook => {
  const [permissionState, setPermissionState] = useState<LocationPermissionState>('unknown');
  const [isPopupVisible, setIsPopupVisible] = useState(false);
  const [hasShownPopup, setHasShownPopup] = useState(false);

  // Check permission state
  const checkPermission = useCallback(async (): Promise<LocationPermissionState> => {
    if (!navigator.geolocation) {
      setPermissionState('denied');
      return 'denied';
    }

    // First try the Permissions API for accurate browser-level permission state
    try {
      if ('permissions' in navigator) {
        const result = await navigator.permissions.query({ name: 'geolocation' as PermissionName });
        console.log('🔍 Browser permission state:', result.state);
        
        if (result.state === 'granted') {
          setPermissionState('granted');
          return 'granted';
        } else if (result.state === 'denied') {
          setPermissionState('denied');
          return 'denied';
        }
        // If 'prompt', the user hasn't made a decision yet
        setPermissionState('prompt');
        return 'prompt';
      }
    } catch (err) {
      console.log('Permissions API not available, using fallback method');
    }

    // Fallback: Try to get current position with a short timeout to check permission
    try {
      await new Promise<GeolocationPosition>((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(
          resolve,
          reject,
          { timeout: 2000, maximumAge: 0 }
        );
      });
      
      setPermissionState('granted');
      return 'granted';
    } catch (error: any) {
      console.log('Location permission check error:', error);
      
      if (error.code === error.PERMISSION_DENIED) {
        setPermissionState('denied');
        return 'denied';
      } else if (error.code === error.POSITION_UNAVAILABLE) {
        // If location services are unavailable, don't show popup automatically
        // This prevents the error from showing when GPS is disabled or signal is poor
        setPermissionState('denied');
        return 'denied';
      } else {
        // For timeout or other errors, set to prompt but don't auto-show popup
        setPermissionState('prompt');
        return 'prompt';
      }
    }
  }, []);

  // Request permission
  const requestPermission = useCallback(async (): Promise<boolean> => {
    if (!navigator.geolocation) {
      return false;
    }

    try {
      await new Promise<GeolocationPosition>((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(
          resolve,
          reject,
          {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 0
          }
        );
      });
      
      setPermissionState('granted');
      setIsPopupVisible(false);
      return true;
    } catch (error: any) {
      if (error.code === error.PERMISSION_DENIED) {
        setPermissionState('denied');
      } else {
        setPermissionState('prompt');
      }
      return false;
    }
  }, []);

  // Show permission popup
  const showPermissionPopup = useCallback(() => {
    setIsPopupVisible(true);
    setHasShownPopup(true);
  }, []);

  // Hide permission popup
  const hidePermissionPopup = useCallback(() => {
    setIsPopupVisible(false);
  }, []);

  // Auto-check permission on mount (silently, no popup)
  useEffect(() => {
    checkPermission();
  }, [checkPermission]);

  // REMOVED: Auto-show popup logic
  // Location popup will only show if explicitly triggered via showPermissionPopup()
  // This makes location completely optional and non-intrusive

  return {
    permissionState,
    isPopupVisible,
    showPermissionPopup,
    hidePermissionPopup,
    requestPermission,
    checkPermission
  };
};
