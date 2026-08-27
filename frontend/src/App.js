import { useEffect } from "react";
import { BrowserRouter, Routes, Route, Navigate, useLocation } from "react-router-dom";
import { Toaster } from "sonner";
import { AuthProvider, useAuth } from "@/context/AuthContext";
import Login from "@/pages/Login";
import DashboardLayout from "@/pages/DashboardLayout";
import Overview from "@/pages/Overview";
import PlansPage from "@/pages/PlansPage";
import AdPage from "@/pages/AdPage";
import SettingsPage from "@/pages/SettingsPage";
import MikrotikPage from "@/pages/MikrotikPage";

function Protected({ children }) {
  const { user, ready } = useAuth();
  const loc = useLocation();
  if (!ready) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[var(--bg)]">
        <div className="h-10 w-10 rounded-full border-4 border-slate-200 border-t-[var(--brand)] animate-spin" />
      </div>
    );
  }
  if (!user) return <Navigate to="/login" state={{ from: loc }} replace />;
  return children;
}

function App() {
  return (
    <AuthProvider>
      <Toaster position="top-right" richColors />
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/"
            element={
              <Protected>
                <DashboardLayout />
              </Protected>
            }
          >
            <Route index element={<Overview />} />
            <Route path="planos" element={<PlansPage />} />
            <Route path="anuncio" element={<AdPage />} />
            <Route path="configuracoes" element={<SettingsPage />} />
            <Route path="mikrotik" element={<MikrotikPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
