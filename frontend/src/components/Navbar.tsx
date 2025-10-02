import { Link, useNavigate } from "react-router-dom";
import { Video, Home, FileText, FolderOpen, LogOut, User, Menu, X } from "lucide-react";
import { useState } from "react";
import { useAuth } from "../contexts/AuthContext";

export default function Navbar() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await logout();
      navigate('/');
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  const toggleMenu = () => setIsMenuOpen(!isMenuOpen);

  return (
    <nav className="bg-gradient-to-r from-slate-900 via-purple-900 to-slate-900 border-b border-purple-500/20 shadow-lg sticky top-0 z-50 backdrop-blur-sm">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Logo Section */}
          <Link to="/dashboard" className="flex items-center space-x-3 group">
            <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-blue-500 rounded-lg flex items-center justify-center transform group-hover:scale-110 transition-transform duration-300">
              <Video className="w-6 h-6 text-white" />
            </div>
            <span className="text-2xl font-bold text-white hidden sm:block">VerifyCall</span>
          </Link>
          
          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-6">
            <Link 
              to="/dashboard" 
              className="flex items-center space-x-2 text-gray-300 hover:text-white transition-colors duration-200 group"
            >
              <Home className="w-4 h-4 group-hover:scale-110 transition-transform" />
              <span>Dashboard</span>
            </Link>
            
            <Link 
              to="/info-form" 
              className="flex items-center space-x-2 text-gray-300 hover:text-white transition-colors duration-200 group"
            >
              <FileText className="w-4 h-4 group-hover:scale-110 transition-transform" />
              <span>Info Form</span>
            </Link>
            
            <Link 
              to="/submissions" 
              className="flex items-center space-x-2 text-gray-300 hover:text-white transition-colors duration-200 group"
            >
              <FolderOpen className="w-4 h-4 group-hover:scale-110 transition-transform" />
              <span>Submissions</span>
            </Link>

            {/* User Info & Logout */}
            {user && (
              <div className="flex items-center space-x-4 ml-4 pl-4 border-l border-purple-500/30">
                <div className="flex items-center space-x-2 text-gray-400">
                  <User className="w-4 h-4" />
                  <span className="text-sm">{user.email}</span>
                </div>
                <button
                  onClick={handleLogout}
                  className="flex items-center space-x-2 bg-red-500/10 hover:bg-red-500/20 text-red-400 hover:text-red-300 px-4 py-2 rounded-lg transition-all duration-200 border border-red-500/20 hover:border-red-500/40"
                >
                  <LogOut className="w-4 h-4" />
                  <span>Logout</span>
                </button>
              </div>
            )}
          </div>

          {/* Mobile Menu Button */}
          <button 
            onClick={toggleMenu}
            className="md:hidden text-white hover:text-purple-400 transition-colors"
          >
            {isMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>

        {/* Mobile Navigation */}
        {isMenuOpen && (
          <div className="md:hidden mt-4 bg-slate-800/95 backdrop-blur-sm rounded-xl p-4 border border-purple-500/20">
            <div className="flex flex-col space-y-3">
              <Link 
                to="/dashboard" 
                onClick={() => setIsMenuOpen(false)}
                className="flex items-center space-x-3 text-gray-300 hover:text-white hover:bg-purple-500/10 px-4 py-3 rounded-lg transition-all duration-200"
              >
                <Home className="w-5 h-5" />
                <span>Dashboard</span>
              </Link>
              
              <Link 
                to="/info-form" 
                onClick={() => setIsMenuOpen(false)}
                className="flex items-center space-x-3 text-gray-300 hover:text-white hover:bg-purple-500/10 px-4 py-3 rounded-lg transition-all duration-200"
              >
                <FileText className="w-5 h-5" />
                <span>Info Form</span>
              </Link>
              
              <Link 
                to="/submissions" 
                onClick={() => setIsMenuOpen(false)}
                className="flex items-center space-x-3 text-gray-300 hover:text-white hover:bg-purple-500/10 px-4 py-3 rounded-lg transition-all duration-200"
              >
                <FolderOpen className="w-5 h-5" />
                <span>Submissions</span>
              </Link>

              {/* Mobile User Info & Logout */}
              {user && (
                <>
                  <div className="border-t border-purple-500/20 my-2"></div>
                  <div className="flex items-center space-x-2 text-gray-400 px-4 py-2">
                    <User className="w-4 h-4" />
                    <span className="text-sm">{user.email}</span>
                  </div>
                  <button
                    onClick={() => {
                      setIsMenuOpen(false);
                      handleLogout();
                    }}
                    className="flex items-center space-x-3 bg-red-500/10 hover:bg-red-500/20 text-red-400 hover:text-red-300 px-4 py-3 rounded-lg transition-all duration-200 border border-red-500/20"
                  >
                    <LogOut className="w-5 h-5" />
                    <span>Logout</span>
                  </button>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}