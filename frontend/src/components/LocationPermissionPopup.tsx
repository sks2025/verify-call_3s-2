import React, { useState, useEffect } from 'react';
import { MapPin, X, AlertCircle, CheckCircle, Clock } from 'lucide-react';

interface LocationPermissionPopupProps {
  isVisible: boolean;
  onPermissionGranted: () => void;
  onPermissionDenied: () => void;
  onClose: () => void;
  userRole: string;
}

const LocationPermissionPopup: React.FC<LocationPermissionPopupProps> = ({
  isVisible,
  onPermissionGranted,
  onPermissionDenied,
  onClose,
  userRole
}) => {
  const [permissionState, setPermissionState] = useState<'checking' | 'granted' | 'denied' | 'prompt'>('checking');
  const [isRequesting, setIsRequesting] = useState(false);
  const [retryCount, setRetryCount] = useState(0);
  const [lastError, setLastError] = useState<string | null>(null);

  useEffect(() => {
    if (isVisible) {
      checkLocationPermission();
    }
  }, [isVisible]);

  const checkLocationPermission = async () => {
    setPermissionState('checking');
    
    if (!navigator.geolocation) {
      setPermissionState('denied');
      return;
    }

    // First, try to use Permissions API to check browser-level permission
    try {
      if ('permissions' in navigator) {
        const result = await navigator.permissions.query({ name: 'geolocation' as PermissionName });
        console.log('Browser permission state:', result.state);
        
        if (result.state === 'granted') {
          setPermissionState('granted');
          return;
        } else if (result.state === 'denied') {
          setPermissionState('denied');
          setLastError('Location access was previously denied. Please reset browser permissions.');
          return;
        }
        // If 'prompt', continue to test with getCurrentPosition
      }
    } catch (err) {
      console.log('Permissions API not available, falling back to getCurrentPosition');
    }

    try {
      // Check if we can get current position without prompting
      await new Promise((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(
          () => resolve(true),
          (error) => {
            if (error.code === error.PERMISSION_DENIED) {
              setPermissionState('denied');
              setLastError('Location access denied. Please check browser settings.');
            } else if (error.code === error.POSITION_UNAVAILABLE) {
              setPermissionState('prompt');
            } else {
              setPermissionState('prompt');
            }
            reject(error);
          },
          { timeout: 1000, maximumAge: 0 }
        );
      });
      
      setPermissionState('granted');
    } catch (error) {
      // Permission not granted or other error
      if (permissionState === 'checking') {
        setPermissionState('prompt');
      }
    }
  };

  const requestLocationPermission = async () => {
    setIsRequesting(true);
    setLastError(null);
    
    // First check if browser-level permission is already denied
    try {
      if ('permissions' in navigator) {
        const result = await navigator.permissions.query({ name: 'geolocation' as PermissionName });
        console.log('Permission state before request:', result.state);
        
        if (result.state === 'denied') {
          setPermissionState('denied');
          setLastError('Location access is blocked in your browser. Please click the location icon in your address bar to enable it.');
          setIsRequesting(false);
          return;
        }
      }
    } catch (err) {
      console.log('Permissions API check failed:', err);
    }
    
    try {
      // First try with high accuracy
      const position = await new Promise<GeolocationPosition>((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(
          resolve,
          reject,
          {
            enableHighAccuracy: true,
            timeout: 15000,
            maximumAge: 0
          }
        );
      });

      setPermissionState('granted');
      setLastError(null);
      onPermissionGranted();
    } catch (error: any) {
      console.error('Location permission error:', error);
      
      // Set appropriate error message
      let errorMessage = 'Unknown location error';
      if (error.code === error.PERMISSION_DENIED) {
        errorMessage = 'Location permission denied. Please click the location icon (🔒) in your browser address bar and select "Allow"';
        setPermissionState('denied');
      } else if (error.code === error.POSITION_UNAVAILABLE) {
        errorMessage = 'Location services unavailable - trying fallback...';
        setLastError(errorMessage);
        
        // If high accuracy fails, try with lower accuracy as fallback
        console.log('High accuracy failed, trying with lower accuracy...');
        try {
          const fallbackPosition = await new Promise<GeolocationPosition>((resolve, reject) => {
            navigator.geolocation.getCurrentPosition(
              resolve,
              reject,
              {
                enableHighAccuracy: false,
                timeout: 20000,
                maximumAge: 300000 // 5 minutes
              }
            );
          });
          
          setPermissionState('granted');
          setLastError(null);
          onPermissionGranted();
          return;
        } catch (fallbackError: any) {
          console.error('Fallback location request also failed:', fallbackError);
          errorMessage = 'Location services unavailable - GPS signal too weak or disabled';
          setPermissionState('prompt');
        }
      } else if (error.code === error.TIMEOUT) {
        errorMessage = 'Location request timed out - please try again';
        setPermissionState('prompt');
      }
      
      setLastError(errorMessage);
      setRetryCount(prev => prev + 1);
    } finally {
      setIsRequesting(false);
    }
  };

  const handleRetry = () => {
    setRetryCount(0);
    checkLocationPermission();
  };

  const handleDeny = () => {
    onPermissionDenied();
    onClose();
  };

  if (!isVisible) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-blue-100 rounded-full">
              <MapPin className="w-6 h-6 text-blue-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900">
              Location Permission Required
            </h3>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {permissionState === 'checking' && (
            <div className="text-center">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
              <p className="text-gray-600">Checking location permission...</p>
            </div>
          )}

          {permissionState === 'prompt' && (
            <div className="space-y-4">
              <div className="flex items-start space-x-3">
                <AlertCircle className="w-5 h-5 text-amber-500 mt-0.5" />
                <div>
                  <p className="text-gray-700">
                    Location access helps us provide better service and accurate records.
                  </p>
                  <p className="text-sm font-medium text-green-600 mt-2">
                    ✓ You can continue the video call without location access
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    Location will be marked as "NA" in the report if not provided.
                  </p>
                </div>
              </div>

              <div className="bg-blue-50 p-4 rounded-lg">
                <h4 className="font-medium text-blue-900 mb-2">Why we request location (Optional):</h4>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>• Verify location for the {userRole === 'doctor' ? 'consultation' : 'visit'}</li>
                  <li>• Provide location-based services</li>
                  <li>• Ensure accurate medical records</li>
                  <li>• Improve service quality</li>
                </ul>
              </div>

              {lastError && (
                <div className="bg-red-50 p-3 rounded-lg">
                  <p className="text-sm text-red-800">
                    <AlertCircle className="w-4 h-4 inline mr-1" />
                    {lastError}
                  </p>
                </div>
              )}

              {retryCount > 0 && (
                <div className="bg-amber-50 p-3 rounded-lg">
                  <p className="text-sm text-amber-800">
                    <Clock className="w-4 h-4 inline mr-1" />
                    Location access failed. Please try these steps:
                  </p>
                  <ul className="text-xs text-amber-700 mt-2 ml-5 space-y-1">
                    <li>• Ensure location services are enabled on your device</li>
                    <li>• Check if you're in an area with good GPS signal</li>
                    <li>• Try moving to a window or outdoor area</li>
                    <li>• Refresh the page and try again</li>
                    <li>• Check your device's privacy settings for location access</li>
                  </ul>
                </div>
              )}

              <div className="flex flex-col gap-2">
                <button
                  onClick={requestLocationPermission}
                  disabled={isRequesting}
                  className="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
                >
                  {isRequesting ? (
                    <div className="flex items-center justify-center">
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                      Requesting...
                    </div>
                  ) : (
                    '✓ Allow Location Access'
                  )}
                </button>
                <button
                  onClick={handleDeny}
                  className="w-full px-4 py-3 bg-gray-200 text-gray-700 hover:bg-gray-300 rounded-lg transition-colors font-medium"
                >
                  Continue Without Location (Report will show NA)
                </button>
              </div>
            </div>
          )}

          {permissionState === 'granted' && (
            <div className="text-center space-y-4">
              <div className="flex justify-center">
                <CheckCircle className="w-12 h-12 text-green-500" />
              </div>
              <div>
                <h4 className="text-lg font-medium text-gray-900 mb-2">
                  Location Access Granted!
                </h4>
                <p className="text-gray-600">
                  Your location will be automatically saved when you turn on video.
                </p>
              </div>
              <button
                onClick={onClose}
                className="w-full bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700 transition-colors"
              >
                Continue
              </button>
            </div>
          )}

          {permissionState === 'denied' && (
            <div className="space-y-4">
              <div className="flex items-start space-x-3">
                <AlertCircle className="w-5 h-5 text-amber-500 mt-0.5" />
                <div>
                  <h4 className="font-medium text-gray-900 mb-2">
                    Location Access Blocked
                  </h4>
                  <p className="text-gray-600 text-sm">
                    Location access was previously denied and is now blocked by your browser.
                  </p>
                  <p className="text-sm font-medium text-green-600 mt-2">
                    ✓ Your video call will continue normally
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    Location will be marked as "NA" in the report.
                  </p>
                </div>
              </div>

              {lastError && (
                <div className="bg-amber-50 p-3 rounded-lg border border-amber-200">
                  <p className="text-sm text-amber-900">
                    <AlertCircle className="w-4 h-4 inline mr-1" />
                    {lastError}
                  </p>
                </div>
              )}

              <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
                <h5 className="font-medium text-blue-900 mb-3 flex items-center">
                  <span className="text-2xl mr-2">🔒</span>
                  Reset Location Permission:
                </h5>
                
                <div className="space-y-3 text-sm text-blue-800">
                  <div className="bg-white p-3 rounded border border-blue-200">
                    <p className="font-medium mb-2">Chrome / Edge / Brave:</p>
                    <ol className="list-decimal ml-4 space-y-1">
                      <li>Click the <strong>lock icon (🔒)</strong> or <strong>site info icon</strong> in the address bar</li>
                      <li>Find "Location" in the permissions list</li>
                      <li>Change it from "Block" to <strong>"Allow"</strong></li>
                      <li>Click "Try Again" below</li>
                    </ol>
                  </div>

                  <div className="bg-white p-3 rounded border border-blue-200">
                    <p className="font-medium mb-2">Firefox:</p>
                    <ol className="list-decimal ml-4 space-y-1">
                      <li>Click the <strong>shield icon</strong> or <strong>info icon (i)</strong> in the address bar</li>
                      <li>Click "Permissions" → "Location"</li>
                      <li>Click the ❌ to clear the permission</li>
                      <li>Click "Try Again" below and allow when prompted</li>
                    </ol>
                  </div>

                  <div className="bg-white p-3 rounded border border-blue-200">
                    <p className="font-medium mb-2">Safari:</p>
                    <ol className="list-decimal ml-4 space-y-1">
                      <li>Safari → Settings → Websites → Location</li>
                      <li>Find this website and change to <strong>"Allow"</strong></li>
                      <li>Refresh the page</li>
                    </ol>
                  </div>
                </div>
              </div>

              <div className="flex flex-col gap-2">
                <button
                  onClick={handleRetry}
                  className="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 transition-colors font-medium"
                >
                  🔄 Try Again
                </button>
                <button
                  onClick={handleDeny}
                  className="w-full px-4 py-3 bg-gray-200 text-gray-700 hover:bg-gray-300 rounded-lg transition-colors font-medium"
                >
                  Continue Meeting Without Location
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default LocationPermissionPopup;
