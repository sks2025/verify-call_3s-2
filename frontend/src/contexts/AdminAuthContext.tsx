import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { 
  AdminUser, 
  adminAPI, 
  setAdminAuthToken, 
  setAdminUser, 
  getAdminAuthToken, 
  getAdminUser,
  isAdminAuthenticated 
} from '../services/api';

interface AdminAuthContextType {
  admin: AdminUser | null;
  isAdminAuthenticated: boolean;
  isLoading: boolean;
  adminLogin: (email: string, password: string) => Promise<void>;
  adminSignup: (email: string, password: string, adminCode: string) => Promise<void>;
  adminLogout: () => Promise<void>;
  refreshAdminProfile: () => Promise<void>;
}

const AdminAuthContext = createContext<AdminAuthContextType | undefined>(undefined);

export const useAdminAuth = () => {
  const context = useContext(AdminAuthContext);
  if (context === undefined) {
    throw new Error('useAdminAuth must be used within an AdminAuthProvider');
  }
  return context;
};

interface AdminAuthProviderProps {
  children: ReactNode;
}

export const AdminAuthProvider: React.FC<AdminAuthProviderProps> = ({ children }) => {
  const [admin, setAdminState] = useState<AdminUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check if admin is already logged in on app start
    const initializeAdminAuth = async () => {
      try {
        const token = getAdminAuthToken();
        const savedAdmin = getAdminUser();
        
        if (token && savedAdmin) {
          setAdminState(savedAdmin);
        }
      } catch (error) {
        console.error('Error initializing admin auth:', error);
        // Clear invalid tokens
        localStorage.removeItem('admin_access_token');
        localStorage.removeItem('admin_user');
      } finally {
        setIsLoading(false);
      }
    };

    initializeAdminAuth();
  }, []);

  const adminLogin = async (email: string, password: string): Promise<void> => {
    try {
      setIsLoading(true);
      console.log('Attempting admin login with:', { email });
      const response = await adminAPI.login(email, password);
      console.log('Admin login response received:', response);
      
      // Store token and admin data
      setAdminAuthToken(response.access_token);
      setAdminUser(response.admin);
      setAdminState(response.admin);
      console.log('Admin login successful, admin stored:', response.admin);
    } catch (error) {
      console.error('Admin login error details:', error);
      console.error('Admin login error message:', error instanceof Error ? error.message : 'Unknown error');
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  const adminSignup = async (email: string, password: string, adminCode: string): Promise<void> => {
    try {
      setIsLoading(true);
      console.log('Attempting admin signup with:', { email });
      const response = await adminAPI.signup(email, password, adminCode);
      console.log('Admin signup response received:', response);
      
      // Store token and admin data
      setAdminAuthToken(response.access_token);
      setAdminUser(response.admin);
      setAdminState(response.admin);
      console.log('Admin signup successful, admin stored:', response.admin);
    } catch (error) {
      console.error('Admin signup error details:', error);
      console.error('Admin signup error message:', error instanceof Error ? error.message : 'Unknown error');
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  const adminLogout = async (): Promise<void> => {
    try {
      setIsLoading(true);
      await adminAPI.logout();
    } catch (error) {
      console.error('Admin logout error:', error);
    } finally {
      // Clear local state regardless of API call success
      localStorage.removeItem('admin_access_token');
      localStorage.removeItem('admin_user');
      setAdminState(null);
      setIsLoading(false);
    }
  };

  const refreshAdminProfile = async (): Promise<void> => {
    try {
      if (isAdminAuthenticated()) {
        const adminProfile = await adminAPI.getProfile();
        setAdminUser(adminProfile);
        setAdminState(adminProfile);
      }
    } catch (error) {
      console.error('Error refreshing admin profile:', error);
      // If profile refresh fails, logout the admin
      await adminLogout();
    }
  };

  const value: AdminAuthContextType = {
    admin,
    isAdminAuthenticated: !!admin,
    isLoading,
    adminLogin,
    adminSignup,
    adminLogout,
    refreshAdminProfile,
  };

  return (
    <AdminAuthContext.Provider value={value}>
      {children}
    </AdminAuthContext.Provider>
  );
};
