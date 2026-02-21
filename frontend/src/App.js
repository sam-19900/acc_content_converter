import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import Configuration from './pages/Configuration';
import Templates from './pages/Templates';
import Conversion from './pages/Conversion';
import BatchJobs from './pages/BatchJobs';
import { Toaster } from './components/ui/sonner';
import './App.css';

function App() {
  return (
    <Router>
      <div className="app-container">
        <Sidebar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/config" element={<Configuration />} />
            <Route path="/templates" element={<Templates />} />
            <Route path="/conversion/:id" element={<Conversion />} />
            <Route path="/conversion" element={<Conversion />} />
            <Route path="/batch-jobs" element={<BatchJobs />} />
          </Routes>
        </main>
        <Toaster position="bottom-right" />
      </div>
    </Router>
  );
}

export default App;
