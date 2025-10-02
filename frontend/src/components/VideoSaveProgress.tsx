import React from 'react';
import { VideoSaveProgress } from '../services/webrtc';

interface VideoSaveProgressProps {
  progress: VideoSaveProgress | null;
  isVisible: boolean;
}

const VideoSaveProgressComponent: React.FC<VideoSaveProgressProps> = ({ progress, isVisible }) => {
  if (!isVisible || !progress) {
    return null;
  }

  const getStageIcon = (stage: string) => {
    switch (stage) {
      case 'processing':
        return '🔄';
      case 'converting':
        return '⚙️';
      case 'uploading':
        return '📤';
      case 'completed':
        return '✅';
      case 'error':
        return '❌';
      default:
        return '⏳';
    }
  };

  const getStageColor = (stage: string) => {
    switch (stage) {
      case 'processing':
        return 'text-blue-600';
      case 'converting':
        return 'text-yellow-600';
      case 'uploading':
        return 'text-purple-600';
      case 'completed':
        return 'text-green-600';
      case 'error':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  };

  const getProgressBarColor = (stage: string) => {
    switch (stage) {
      case 'processing':
        return 'bg-blue-500';
      case 'converting':
        return 'bg-yellow-500';
      case 'uploading':
        return 'bg-purple-500';
      case 'completed':
        return 'bg-green-500';
      case 'error':
        return 'bg-red-500';
      default:
        return 'bg-gray-500';
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4 shadow-xl">
        <div className="text-center">
          {/* Stage Icon */}
          <div className="text-4xl mb-4">
            {getStageIcon(progress.stage)}
          </div>
          
          {/* Progress Message */}
          <h3 className={`text-lg font-semibold mb-4 ${getStageColor(progress.stage)}`}>
            {progress.message}
          </h3>
          
          {/* Progress Bar */}
          <div className="w-full bg-gray-200 rounded-full h-3 mb-4">
            <div 
              className={`h-3 rounded-full transition-all duration-500 ease-out ${getProgressBarColor(progress.stage)}`}
              style={{ width: `${progress.progress}%` }}
            ></div>
          </div>
          
          {/* Progress Percentage */}
          <div className="text-sm text-gray-600">
            {progress.progress}% Complete
          </div>
          
          {/* Stage Indicator */}
          <div className="mt-4 flex justify-center space-x-2">
            {['processing', 'converting', 'uploading', 'completed'].map((stage, index) => (
              <div
                key={stage}
                className={`w-3 h-3 rounded-full ${
                  progress.stage === stage 
                    ? getProgressBarColor(progress.stage)
                    : progress.stage === 'error' || (index > ['processing', 'converting', 'uploading', 'completed'].indexOf(progress.stage))
                    ? 'bg-gray-300'
                    : 'bg-gray-400'
                }`}
              />
            ))}
          </div>
          
          {/* Error Message */}
          {progress.stage === 'error' && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
              <p className="text-red-700 text-sm">
                {progress.message}
              </p>
            </div>
          )}
          
          {/* Success Message */}
          {progress.stage === 'completed' && (
            <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded-md">
              <p className="text-green-700 text-sm">
                Video has been saved successfully! You can now continue with your session.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default VideoSaveProgressComponent;
