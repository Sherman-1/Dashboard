import React, { useState } from 'react';
import SensitivityChart from './visualizations/SensitivityChart';
import RescueHeatmap from './visualizations/RescueHeatmap';
import LengthChart from './visualizations/LengthChart';

const Dashboard = ({ datasetType }) => {
    const [activeTab, setActiveTab] = useState('sensitivity');

    const tabs = [
        { id: 'sensitivity', label: 'Sensitivity Baseline' },
        { id: 'rescue', label: 'Rescue Analysis' },
        { id: 'length', label: 'Length Bias' },
    ];

    return (
        <div className="flex-1 h-screen overflow-auto bg-slate-50 p-8">
            <div className="max-w-6xl mx-auto">
                <header className="mb-8">
                    <h2 className="text-2xl font-bold text-slate-800">
                        {datasetType} Dataset Analysis
                    </h2>
                    <p className="text-slate-500">
                        Analyzing structural predictions using ProtT5 models.
                    </p>
                </header>

                <div className="mb-8 border-b border-slate-200">
                    <nav className="-mb-px flex space-x-8">
                        {tabs.map((tab) => (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                className={`
                                    whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm transition-colors
                                    ${activeTab === tab.id
                                        ? 'border-blue-500 text-blue-600'
                                        : 'border-transparent text-slate-500 hover:text-slate-700 hover:border-slate-300'}
                                `}
                            >
                                {tab.label}
                            </button>
                        ))}
                    </nav>
                </div>

                <div className="animate-fade-in-up">
                    {activeTab === 'sensitivity' && <SensitivityChart datasetType={datasetType} />}
                    {activeTab === 'rescue' && <RescueHeatmap datasetType={datasetType} />}
                    {activeTab === 'length' && <LengthChart datasetType={datasetType} />}
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
