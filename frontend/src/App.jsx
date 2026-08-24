import { useEffect, useState } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';

import { clearToken, getToken } from './api.js';
import AuthPage from './pages/AuthPage.jsx';
import Dashboard from './pages/Dashboard.jsx';
import ReviewDetail from './pages/ReviewDetail.jsx';

function ProtectedApp({ onLogout }) {
  return (
    <Routes>
      <Route path="/" element={<Dashboard onLogout={onLogout} />} />
      <Route
        path="/repositories/:githubRepoId/pull-requests/:prNumber"
        element={<ReviewDetail />}
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default function App() {
  const [authenticated, setAuthenticated] = useState(Boolean(getToken()));

  useEffect(() => {
    function handleAuthExpired() {
      setAuthenticated(false);
    }

    window.addEventListener(
      'repo-buddy-auth-expired',
      handleAuthExpired
    );

    return () => {
      window.removeEventListener(
        'repo-buddy-auth-expired',
        handleAuthExpired
      );
    };
  }, []);

  function logout() {
    clearToken();
    setAuthenticated(false);
  }

  if (!authenticated) {
    return <AuthPage onAuthenticated={() => setAuthenticated(true)} />;
  }

  return <ProtectedApp onLogout={logout} />;
}
