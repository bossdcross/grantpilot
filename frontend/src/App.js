import "@/App.css";
import { BrowserRouter, Routes, Route, useLocation } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import { Toaster } from "./components/ui/sonner";
import ProtectedRoute from "./components/ProtectedRoute";
import AuthCallback from "./pages/AuthCallback";
import LandingPage from "./pages/LandingPage";
import Dashboard from "./pages/Dashboard";
import Profile from "./pages/Profile";
import IRBProtocolsList from "./pages/IRBProtocolsList";
import IRBProtocolEditor from "./pages/IRBProtocolEditor";
import GrantsList from "./pages/GrantsList";
import GrantEditor from "./pages/GrantEditor";
import CustomGrants from "./pages/CustomGrants";

function AppRouter() {
  const location = useLocation();
  
  // Check URL fragment for session_id - handle OAuth callback
  if (location.hash?.includes('session_id=')) {
    return <AuthCallback />;
  }
  
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route 
        path="/dashboard" 
        element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/profile" 
        element={
          <ProtectedRoute>
            <Profile />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/irb-protocols" 
        element={
          <ProtectedRoute>
            <IRBProtocolsList />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/irb-protocols/:protocolId" 
        element={
          <ProtectedRoute>
            <IRBProtocolEditor />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/grants" 
        element={
          <ProtectedRoute>
            <GrantsList />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/grants/:grantId" 
        element={
          <ProtectedRoute>
            <GrantEditor />
          </ProtectedRoute>
        } 
      />
      <Route 
        path="/custom-grants" 
        element={
          <ProtectedRoute>
            <CustomGrants />
          </ProtectedRoute>
        } 
      />
    </Routes>
  );
}

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AuthProvider>
          <AppRouter />
          <Toaster position="top-right" richColors />
        </AuthProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;
