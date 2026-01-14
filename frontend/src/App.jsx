import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import Dashboard from './components/Dashboard';
import { api } from './api';

function App() {
  const [datasetType, setDatasetType] = useState('Canonical');
  const [uploadStatus, setUploadStatus] = useState('idle'); // idle, success, error

  useEffect(() => {
    // Check if data is already loaded (e.g. defaults)
    const checkData = async () => {
      try {
        const status = await api.checkStatus();
        if (status.loaded) {
          setUploadStatus('success');
        }
      } catch (e) {
        // ignore
      }
    };
    checkData();
  }, []);

  const handleUpload = async (formData) => {
    try {
      setUploadStatus('uploading');
      await api.loadData(formData);
      setUploadStatus('success');
      // Reload to ensure deep components refresh if needed, though state change might be enough
      // But if we just switch from 'success' (default) to 'success' (new), 
      // we might want to force a refresh.
      window.location.reload();
    } catch (err) {
      console.error(err);
      setUploadStatus('error');
    }
  };

  return (
    <div className="flex h-screen bg-slate-50 font-sans text-slate-900">
      <Sidebar
        onUpload={handleUpload}
        onDatasetChange={setDatasetType}
        datasetType={datasetType}
        uploadStatus={uploadStatus}
      />
      <Dashboard datasetType={datasetType} />
    </div>
  );
}

export default App;
