import { Routes, Route, useLocation } from 'react-router-dom';
import { useEffect } from 'react';
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import DashboardLayout from './components/DashboardLayout';
import HomePage from './pages/HomePage';
import DashboardOverview from './pages/DashboardOverview';
import ResearchPage from './pages/ResearchPage';
import TeamPage from './pages/TeamPage';
import ResourcesPage from './pages/ResourcesPage';
import { initResearchReconnect } from './store/research';

gsap.registerPlugin(ScrollTrigger);

// Reconnect to any active research task on app load
initResearchReconnect();

function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
    ScrollTrigger.refresh();
  }, [pathname]);
  return null;
}

function App() {
  const { pathname } = useLocation();
  const isDashboard = pathname.startsWith('/dashboard');

  if (isDashboard) {
    return (
      <div className="min-h-screen bg-fresh-bg text-ink-primary">
        <ScrollToTop />
        <Routes>
          <Route path="/dashboard" element={<DashboardLayout />}>
            <Route index element={<DashboardOverview />} />
            <Route path="research" element={<ResearchPage />} />
            <Route path="team" element={<TeamPage />} />
            <Route path="resources" element={<ResourcesPage />} />
          </Route>
        </Routes>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col bg-fresh-bg text-ink-primary">
      <ScrollToTop />
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<HomePage />} />
        </Routes>
      </main>
      <Footer />
    </div>
  );
}

export default App;
