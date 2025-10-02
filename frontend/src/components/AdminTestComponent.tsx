import React, { useState } from 'react';
import { Shield, UserPlus, LogOut, Eye } from 'lucide-react';
import { useAdminAuth } from '../contexts/AdminAuthContext';
import AdminLoginModal from './AdminLoginModal';
import AdminSignupModal from './AdminSignupModal';

const AdminTestComponent: React.FC = () => {
  const { isAdminAuthenticated, admin, adminLogout } = useAdminAuth();
  const [showLoginModal, setShowLoginModal] = useState(false);
  const [showSignupModal, setShowSignupModal] = useState(false);

  const handleLoginSuccess = () => {
    console.log('Admin login successful!');
  };

  const handleSignupSuccess = () => {
    console.log('Admin signup successful!');
  };

  const handleLogout = async () => {
    try {
      await adminLogout();
      console.log('Admin logout successful!');
    } catch (error) {
      console.error('Admin logout error:', error);
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
      <div className="flex items-center space-x-3 mb-6">
        <div className="p-2 bg-purple-100 rounded-lg">
          <Shield className="w-6 h-6 text-purple-600" />
        </div>
        <div>
          <h3 className="text-lg font-semibold text-gray-900">Admin Authentication Test</h3>
          <p className="text-sm text-gray-600">Test admin login, signup, and logout functionality</p>
        </div>
      </div>

      {isAdminAuthenticated ? (
        <div className="space-y-4">
          <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
            <div className="flex items-center space-x-2 mb-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span className="text-sm font-medium text-green-800">Admin Authenticated</span>
            </div>
            <div className="text-sm text-green-700">
              <p><strong>Email:</strong> {admin?.email}</p>
              <p><strong>Role:</strong> {admin?.role}</p>
              <p><strong>Status:</strong> {admin?.is_active ? 'Active' : 'Inactive'}</p>
              <p><strong>ID:</strong> {admin?.id}</p>
            </div>
          </div>

          <div className="flex space-x-3">
            <button
              onClick={() => window.location.href = '/admin/dashboard'}
              className="flex items-center space-x-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
            >
              <Eye className="w-4 h-4" />
              <span>View Dashboard</span>
            </button>
            <button
              onClick={handleLogout}
              className="flex items-center space-x-2 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
            >
              <LogOut className="w-4 h-4" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="p-4 bg-gray-50 border border-gray-200 rounded-lg">
            <div className="flex items-center space-x-2 mb-2">
              <div className="w-2 h-2 bg-gray-400 rounded-full"></div>
              <span className="text-sm font-medium text-gray-700">Not Authenticated</span>
            </div>
            <p className="text-sm text-gray-600">Please login or signup to access admin features</p>
          </div>

          <div className="flex space-x-3">
            <button
              onClick={() => setShowLoginModal(true)}
              className="flex items-center space-x-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
            >
              <Shield className="w-4 h-4" />
              <span>Admin Login</span>
            </button>
            <button
              onClick={() => setShowSignupModal(true)}
              className="flex items-center space-x-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
            >
              <UserPlus className="w-4 h-4" />
              <span>Admin Signup</span>
            </button>
          </div>

          <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <p className="text-xs text-blue-600">
              <strong>Test Credentials:</strong><br />
              Use the admin signup with admin code "admin123" to create a test admin account,<br />
              or use existing admin credentials to login.
            </p>
          </div>
        </div>
      )}

      {/* Modals */}
      <AdminLoginModal
        isOpen={showLoginModal}
        onClose={() => setShowLoginModal(false)}
        onSuccess={handleLoginSuccess}
      />

      <AdminSignupModal
        isOpen={showSignupModal}
        onClose={() => setShowSignupModal(false)}
        onSuccess={handleSignupSuccess}
      />
    </div>
  );
};

export default AdminTestComponent;
