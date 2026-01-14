import React, { useState } from 'react';
import { Upload, FileUp, CheckCircle, AlertCircle } from 'lucide-react';

const Sidebar = ({ onUpload, onDatasetChange, datasetType, uploadStatus }) => {
    const [files, setFiles] = useState({
        canonical_standard: null,
        canonical_robust: null,
        iorfs_standard: null,
        iorfs_robust: null
    });

    const handleFileChange = (e, key) => {
        setFiles({ ...files, [key]: e.target.files[0] });
    };

    const handleUpload = () => {
        const formData = new FormData();
        formData.append('canonical_standard', files.canonical_standard);
        formData.append('canonical_robust', files.canonical_robust);
        formData.append('iorfs_standard', files.iorfs_standard);
        formData.append('iorfs_robust', files.iorfs_robust);
        onUpload(formData);
    };

    return (
        <div className="w-80 bg-white border-r border-slate-200 h-screen p-6 flex flex-col shadow-sm">
            <h1 className="text-2xl font-bold text-slate-800 mb-6">MicroProtein<span className="text-blue-600">Viz</span></h1>

            <div className="mb-8">
                <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-4">Data Upload</h2>
                <div className="space-y-4">
                    {['Canonical_Standard', 'Canonical_Robust', 'iORFs_Standard', 'iORFs_Robust'].map((name) => {
                        const key = name.toLowerCase();
                        return (
                            <div key={key}>
                                <label className="block text-xs font-medium text-slate-700 mb-1">{name.replace('_', ' ')}</label>
                                <input
                                    type="file"
                                    accept=".csv"
                                    onChange={(e) => handleFileChange(e, key)}
                                    className="block w-full text-xs text-slate-500
                                      file:mr-4 file:py-2 file:px-4
                                      file:rounded-md file:border-0
                                      file:text-xs file:font-semibold
                                      file:bg-blue-50 file:text-blue-700
                                      hover:file:bg-blue-100
                                    "/>
                            </div>
                        );
                    })}

                    <button
                        onClick={handleUpload}
                        disabled={Object.values(files).some(f => !f)}
                        className="w-full flex items-center justify-center gap-2 mt-4 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-slate-300 disabled:cursor-not-allowed transition-colors"
                    >
                        <Upload size={16} />
                        Upload Data
                    </button>

                    {uploadStatus === 'success' && (
                        <div className="flex items-center gap-2 text-green-600 text-sm mt-2">
                            <CheckCircle size={16} /> Data Loaded Successfully
                        </div>
                    )}
                    {uploadStatus === 'error' && (
                        <div className="flex items-center gap-2 text-red-600 text-sm mt-2">
                            <AlertCircle size={16} /> Upload Failed
                        </div>
                    )}
                </div>
            </div>

            <div className="mb-8">
                <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-4">Settings</h2>
                <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg">
                    <span className="text-sm font-medium text-slate-700">Dataset Focus</span>
                    <div className="flex bg-slate-200 rounded p-1">
                        <button
                            className={`px-3 py-1 text-xs rounded font-medium transition-all ${datasetType === 'Canonical' ? 'bg-white shadow text-blue-700' : 'text-slate-500'}`}
                            onClick={() => onDatasetChange('Canonical')}
                        >
                            Canonical
                        </button>
                        <button
                            className={`px-3 py-1 text-xs rounded font-medium transition-all ${datasetType === 'iORFs' ? 'bg-white shadow text-blue-700' : 'text-slate-500'}`}
                            onClick={() => onDatasetChange('iORFs')}
                        >
                            iORFs
                        </button>
                    </div>
                </div>
            </div>

            <div className="mt-auto pt-6 border-t border-slate-100">
                <p className="text-xs text-slate-400">
                    Scientific Analysis Dashboard<br />
                    v1.0.0
                </p>
            </div>
        </div>
    );
};

export default Sidebar;
