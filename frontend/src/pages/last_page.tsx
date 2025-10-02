import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { CheckCircle, Home, Sparkles, Download, Share2 } from 'lucide-react';

const SuccessPage = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [claimId, setClaimId] = useState<string>('');
  const [isDownloading, setIsDownloading] = useState(false);

  useEffect(() => {
    // Get claim ID from navigation state or localStorage
    const claimFromState = location.state?.claimNumber;
    const claimFromStorage = Object.keys(localStorage)
      .find(key => key.startsWith('claim_status_'))
      ?.replace('claim_status_', '');
    
    const finalClaimId = claimFromState || claimFromStorage || '';
    setClaimId(finalClaimId);
    console.log('Claim ID for download:', finalClaimId);
  }, [location]);

  const handleGoHome = () => {
    // Navigate to the claim dashboard
    navigate('/dashboard');
  };

  const handleDownload = async () => {
    if (!claimId) {
      alert('Claim ID not found. Please try again from the dashboard.');
      return;
    }

    setIsDownloading(true);
    
    try {
      const response = await fetch(
        `http://localhost:5000/api/webrtc/claims/${claimId}/pdf/download`,
        {
          method: 'GET',
          headers: {
            'Accept': 'application/pdf',
          },
        }
      );

      if (!response.ok) {
        throw new Error(`Failed to download PDF: ${response.statusText}`);
      }

      // Get the PDF blob
      const blob = await response.blob();
      
      // Create a download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `claim_report_${claimId}.pdf`;
      
      // Trigger download
      document.body.appendChild(link);
      link.click();
      
      // Cleanup
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      console.log('PDF downloaded successfully');
    } catch (error) {
      console.error('Error downloading PDF:', error);
      alert('Failed to download PDF. Please try again or contact support.');
    } finally {
      setIsDownloading(false);
    }
  };

  const handleShare = () => {
    console.log('Sharing report...');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-950 via-purple-900 to-pink-900 relative overflow-hidden">
      {/* Animated Background Elements */}
      <div className="absolute inset-0">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-gradient-to-r from-blue-400/20 to-purple-600/20 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-gradient-to-r from-pink-400/20 to-purple-500/20 rounded-full blur-3xl animate-pulse delay-1000"></div>
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-64 h-64 bg-gradient-to-r from-cyan-400/10 to-blue-500/10 rounded-full blur-2xl animate-pulse delay-500"></div>
      </div>

      {/* Glassmorphism Navigation */}
      <nav className="relative z-10 bg-white/5 backdrop-blur-xl border-b border-white/10 shadow-xl">
        <div className="max-w-7xl mx-auto px-6 lg:px-8">
          <div className="flex items-center justify-between h-20">
            <div className="flex items-center space-x-8">
              <div className="flex items-center space-x-3">
                <div className="w-10 h-10 bg-gradient-to-tr from-blue-400 to-purple-500 rounded-xl flex items-center justify-center shadow-lg">
                  <div className="w-5 h-5 bg-white rounded-md"></div>
                </div>
                <div>
                  <span className="text-white font-bold text-xl">VerifyCall</span>
                  <p className="text-white/60 text-xs">Insurance Claims Verification</p>
                </div>
              </div>
              <div className="hidden md:flex space-x-8">
                <button className="text-white/70 hover:text-white transition-all duration-300 text-sm font-medium">Home</button>
                <button className="text-white/70 hover:text-white transition-all duration-300 text-sm font-medium">Info</button>
                <button className="text-white/70 hover:text-white transition-all duration-300 text-sm font-medium">Form</button>
                <button className="text-white/70 hover:text-white transition-all duration-300 text-sm font-medium">Submissions</button>
              </div>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="relative z-10 flex items-center justify-center min-h-[calc(100vh-80px)] px-6">
        <div className="text-center max-w-2xl mx-auto">
          {/* Success Animation Container */}
          <div className="mb-12 relative">
            {/* Animated Success Icon */}
            <div className="relative">
              <div className="w-32 h-32 bg-gradient-to-tr from-emerald-400 to-cyan-400 rounded-full flex items-center justify-center mx-auto shadow-2xl shadow-emerald-500/25 animate-bounce">
                <CheckCircle className="w-16 h-16 text-white" strokeWidth={2} />
              </div>
              
              {/* Sparkle Effects */}
              <div className="absolute -top-2 -right-2 text-yellow-300 animate-pulse">
                <Sparkles className="w-8 h-8" />
              </div>
              <div className="absolute -bottom-2 -left-2 text-pink-300 animate-pulse delay-300">
                <Sparkles className="w-6 h-6" />
              </div>
              <div className="absolute top-1/2 -right-8 text-blue-300 animate-pulse delay-700">
                <Sparkles className="w-4 h-4" />
              </div>
            </div>

            {/* Floating particles */}
            <div className="absolute inset-0 pointer-events-none">
              {[...Array(6)].map((_, i) => (
                <div
                  key={i}
                  className={`absolute w-2 h-2 bg-gradient-to-r from-blue-400 to-purple-500 rounded-full animate-ping opacity-75`}
                  style={{
                    top: `${Math.random() * 100}%`,
                    left: `${Math.random() * 100}%`,
                    animationDelay: `${i * 0.5}s`,
                  }}
                ></div>
              ))}
            </div>
          </div>

          {/* Success Message with Gradient Text */}
          <div className="mb-8">
            <h1 className="text-5xl md:text-6xl font-black mb-4 bg-gradient-to-r from-white via-blue-100 to-purple-200 bg-clip-text text-transparent leading-tight">
              Your report generated successfully
            </h1>
            
            <p className="text-xl text-white/80 font-light leading-relaxed max-w-lg mx-auto">
              Your insurance claim verification report has been processed with cutting-edge technology and is ready for review.
            </p>
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center mb-8">
            {/* Primary CTA */}
            <button
              onClick={handleGoHome}
              className="group relative overflow-hidden bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 hover:from-blue-500 hover:via-purple-500 hover:to-pink-500 text-white font-bold py-4 px-8 rounded-2xl transition-all duration-500 transform hover:scale-105 hover:-translate-y-1 shadow-2xl shadow-purple-500/25 min-w-[200px]"
            >
              <div className="absolute inset-0 bg-gradient-to-r from-white/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="relative flex items-center justify-center space-x-3">
                <Home className="w-6 h-6" />
                <span className="text-lg">Go to Home Page</span>
              </div>
            </button>

            {/* Secondary Actions */}
            <div className="flex gap-3">
              <button
                onClick={handleDownload}
                disabled={isDownloading || !claimId}
                className="group bg-white/10 hover:bg-white/20 backdrop-blur-sm text-white font-semibold py-4 px-4 rounded-2xl transition-all duration-300 transform hover:scale-105 border border-white/20 hover:border-white/30 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
                title="Download PDF Report"
              >
                {isDownloading ? (
                  <div className="w-6 h-6 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                ) : (
                  <Download className="w-6 h-6" />
                )}
              </button>
              
              <button
                onClick={handleShare}
                className="group bg-white/10 hover:bg-white/20 backdrop-blur-sm text-white font-semibold py-4 px-4 rounded-2xl transition-all duration-300 transform hover:scale-105 border border-white/20 hover:border-white/30"
                title="Share Report"
              >
                <Share2 className="w-6 h-6" />
              </button>
            </div>
          </div>

          {/* Stats or Additional Info */}
          <div className="grid grid-cols-3 gap-6 max-w-md mx-auto">
            <div className="bg-white/5 backdrop-blur-sm rounded-2xl p-4 border border-white/10">
              <div className="text-2xl font-bold text-white mb-1">{claimId || '---'}</div>
              <div className="text-white/60 text-sm">Claim ID</div>
            </div>
            <div className="bg-white/5 backdrop-blur-sm rounded-2xl p-4 border border-white/10">
              <div className="text-2xl font-bold text-emerald-400 mb-1">✓</div>
              <div className="text-white/60 text-sm">Verified</div>
            </div>
            <div className="bg-white/5 backdrop-blur-sm rounded-2xl p-4 border border-white/10">
              <div className="text-2xl font-bold text-white mb-1">PDF</div>
              <div className="text-white/60 text-sm">Format</div>
            </div>
          </div>
        </div>
      </div>

      {/* Floating geometric shapes */}
      <div className="absolute top-20 left-10 w-4 h-4 bg-blue-400/30 rounded-full animate-bounce delay-1000"></div>
      <div className="absolute top-40 right-20 w-3 h-3 bg-pink-400/40 rounded-full animate-bounce delay-1500"></div>
      <div className="absolute bottom-40 left-20 w-2 h-2 bg-purple-400/50 rounded-full animate-bounce delay-2000"></div>
      <div className="absolute bottom-20 right-40 w-5 h-5 bg-cyan-400/30 rounded-full animate-bounce delay-500"></div>
    </div>
  );
};

export default SuccessPage;