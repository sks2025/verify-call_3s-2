import { Routes, Route, Navigate } from "react-router-dom"
import { AuthProvider } from "./contexts/AuthContext"
import { AdminAuthProvider } from "./contexts/AdminAuthContext"
import ProtectedRoute from "./components/ProtectedRoute"
import AdminProtectedRoute from "./components/AdminProtectedRoute"
import Navbar from "./components/Navbar"
import Home from "./pages/Homepage"
import Dashboard from "./pages/Dashboard"
import InfoForm from "./pages/Inform"
import FormSubmissions from "./pages/FormSubmissions"
import MultiStepForm from "./pages/MultiStepForm"
import PreviewPage from "./pages/PreviewPage"
import VideoVerification from "./pages/VideoVerification"
import MeetingPage from "./pages/MeetingPage"
import VideoCallPage from "./pages/VideoCallPage"
import VideoCallDemo from "./pages/VideoCallDemo"
import WebSocketTest from "./components/WebSocketTest"
import LocalVideoTest from "./components/LocalVideoTest"
import CreateClaimForm from "./pages/CreateClaimForm"
import SuccessPage from "./pages/last_page"
import AdminLogin from "./pages/AdminLogin"
import AdminSignup from "./pages/AdminSignup"
import AdminDashboard from "./pages/AdminDashboard"

export default function App() {
  return (
    <AuthProvider>
      <AdminAuthProvider>
        <div>
          <Routes>
            {/* Public Routes */}
            <Route path="/" element={<Home />} />
            
            {/* Admin Routes */}
            <Route path="/admin/login" element={<AdminLogin />} />
            <Route path="/admin/signup" element={<AdminSignup />} />
            <Route 
              path="/admin/dashboard" 
              element={
                <AdminProtectedRoute>
                  <AdminDashboard />
                </AdminProtectedRoute>
              } 
            />
            
            {/* Protected Routes */}
          <Route 
            path="/dashboard" 
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/create-claim" 
            element={
              <ProtectedRoute>
                <CreateClaimForm onBack={() => window.history.back()} />
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/info-form" 
            element={
              <ProtectedRoute>
                <div>
                  <Navbar />
                  <main style={{ padding: 16 }}>
                    <InfoForm />
                  </main>
                </div>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/preview-page" 
            element={
              <ProtectedRoute>
                <div>
                  <Navbar />
                  <main style={{ padding: 16 }}>
                    <PreviewPage />
                  </main>
                </div>
              </ProtectedRoute>
            } 
          />
          <Route 
            path="/video-verification" 
            element={
              <ProtectedRoute>
                <div>
                  <Navbar />
                  <main style={{ padding: 16 }}>
                    <VideoVerification />
                  </main>
                </div>
              </ProtectedRoute>
            } 
          />
          <Route
            path="/multi-step-form/:claimNumber"
            element={
              <ProtectedRoute>
                <div>
                  <Navbar />
                  <main style={{ padding: 16 }}>
                    <MultiStepForm />
                  </main>
                </div>
              </ProtectedRoute>
            }
          />
          <Route 
            path="/submissions" 
            element={
              <ProtectedRoute>
                <div>
                  <Navbar />
                  <main style={{ padding: 16 }}>
                    <FormSubmissions />
                  </main>
                </div>
              </ProtectedRoute>
            } 
          />
          <Route
            path="/meeting"
            element={
              <ProtectedRoute>
                <MeetingPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/video-call"
            element={<VideoCallPage />}
          />
          <Route
            path="/websocket-test"
            element={<WebSocketTest />}
          />
          <Route
            path="/local-video-test"
            element={<LocalVideoTest />}
          />
          <Route
            path="/video-call-demo"
            element={
              <ProtectedRoute>
                <VideoCallDemo />
              </ProtectedRoute>
            }
          />
          <Route
            path="/last-page"
            element={
              <ProtectedRoute>
                <SuccessPage />
              </ProtectedRoute>
            }
          />

            {/* Catch all route */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </div>
      </AdminAuthProvider>
    </AuthProvider>
  )
}
