import React, { useEffect, useState } from 'react';
import Plot from 'react-plotly.js';
import { api } from '../../api';
import InfoTooltip from '../ui/InfoTooltip';

/*
 * Length Analysis Philosophy (from sensitivity.py):
 * 
 * Microproteins are, by definition, short. This analysis explores how protein LENGTH
 * affects model performance and sensitivity.
 * 
 * Key Questions:
 * 1. Instability vs Length: Are smaller proteins more likely to change classification?
 * 2. Rescue Profile: What lengths of proteins are being "rescued" by the Robust model?
 * 3. Confidence Drop: Does the model lose more confidence on shorter proteins?
 * 4. Null Rate: Is the Standard model putting all short proteins in "Null"?
 */

const PLOT_INFO = {
    instability: "Shows how often each model changes its prediction when Met is removed, grouped by protein length. " +
        "Higher % = more instability. Short proteins (20-30aa) often show higher instability.",
    rescue: "Distribution of protein lengths that were 'rescued' - i.e., classified as Null by Standard but " +
        "correctly annotated by Robust. A peak at short lengths confirms the model's utility for microproteins.",
    confidence: "Average drop in prediction confidence (probability) when Met is removed. " +
        "Larger drops indicate the model is less certain about truncated sequences.",
    null_rate: "Percentage of proteins classified as 'Null' (uninterpretable) on truncated (NoMet) data. " +
        "The Standard model typically shows higher Null rates for short proteins."
};

const LengthChart = ({ datasetType }) => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            try {
                const res = await api.getLengthAnalysis(datasetType);
                setData(res);
            } catch (err) {
                console.error("Failed to fetch length analysis", err);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [datasetType]);

    if (loading) return <div className="p-8 text-center text-slate-500">Loading Length Data...</div>;
    if (!data) return <div className="p-8 text-center text-slate-500">No data available</div>;

    const bins = data.bins;

    return (
        <div className="space-y-6">
            <div className="flex items-center">
                <h3 className="text-xl font-bold text-slate-800">Length & Sensitivity Analysis</h3>
                <InfoTooltip text="This panel explores the relationship between protein length and model behavior. Microproteins are short, making these patterns particularly relevant." />
            </div>
            <p className="text-sm text-slate-500 -mt-4">
                Analyzing how protein length affects model stability and prediction quality.
            </p>

            <div className="grid grid-cols-2 gap-6">
                {/* Panel 1: Instability */}
                <div className="bg-white p-4 rounded shadow-sm">
                    <div className="flex items-center mb-1">
                        <h4 className="font-semibold text-slate-700">Instability vs Length</h4>
                        <InfoTooltip text={PLOT_INFO.instability} />
                    </div>
                    <p className="text-xs text-slate-400 mb-2 italic">% of sequences changing class when Met is removed</p>
                    <Plot
                        data={[
                            { x: bins, y: data.instability.std, type: 'scatter', mode: 'lines+markers', name: 'Standard', line: { color: '#34495e' } },
                            { x: bins, y: data.instability.rob, type: 'scatter', mode: 'lines+markers', name: 'Robust', line: { color: '#2ecc71' } }
                        ]}
                        layout={{ height: 300, margin: { l: 50, r: 20, t: 20, b: 40 }, yaxis: { title: '% Instability' }, xaxis: { title: 'Length (aa)' } }}
                        useResizeHandler={true} style={{ width: '100%' }}
                        config={{ displayModeBar: false }}
                    />
                </div>

                {/* Panel 2: Rescue Histogram */}
                <div className="bg-white p-4 rounded shadow-sm">
                    <div className="flex items-center mb-1">
                        <h4 className="font-semibold text-slate-700">Rescue Profile</h4>
                        <InfoTooltip text={PLOT_INFO.rescue} />
                    </div>
                    <p className="text-xs text-slate-400 mb-2 italic">Length distribution of "rescued" proteins (Null → Globular)</p>
                    <Plot
                        data={[
                            { x: data.rescue_histogram, type: 'histogram', marker: { color: 'orange' }, nbinsx: 15 }
                        ]}
                        layout={{ height: 300, margin: { l: 50, r: 20, t: 20, b: 40 }, xaxis: { title: 'Protein Length (aa)' }, yaxis: { title: 'Count' } }}
                        useResizeHandler={true} style={{ width: '100%' }}
                        config={{ displayModeBar: false }}
                    />
                </div>

                {/* Panel 3: Confidence Drop */}
                <div className="bg-white p-4 rounded shadow-sm">
                    <div className="flex items-center mb-1">
                        <h4 className="font-semibold text-slate-700">Confidence Drop</h4>
                        <InfoTooltip text={PLOT_INFO.confidence} />
                    </div>
                    <p className="text-xs text-slate-400 mb-2 italic">Average probability delta (P_Met - P_NoMet) by length</p>
                    {data.confidence_drops && (data.confidence_drops.std.length > 0) ? (
                        <Plot
                            data={[
                                { x: bins, y: data.confidence_drops.std, type: 'bar', name: 'Std Drop', marker: { color: '#34495e' } },
                                { x: bins, y: data.confidence_drops.rob, type: 'bar', name: 'Rob Drop', marker: { color: '#2ecc71' } }
                            ]}
                            layout={{
                                barmode: 'group',
                                yaxis: { title: 'Δ Probability' },
                                xaxis: { title: 'Length (aa)' },
                                height: 300,
                                margin: { l: 50, r: 20, t: 20, b: 40 }
                            }}
                            useResizeHandler={true} style={{ width: '100%' }}
                            config={{ displayModeBar: false }}
                        />
                    ) : (
                        <div className="flex items-center justify-center h-64">
                            <p className="text-slate-400 italic">No probability data available in source CSVs</p>
                        </div>
                    )}
                </div>

                {/* Panel 4: Null Rate */}
                <div className="bg-white p-4 rounded shadow-sm">
                    <div className="flex items-center mb-1">
                        <h4 className="font-semibold text-slate-700">Null Rate</h4>
                        <InfoTooltip text={PLOT_INFO.null_rate} />
                    </div>
                    <p className="text-xs text-slate-400 mb-2 italic">% classified as 'Null' on truncated data, by length</p>
                    <Plot
                        data={[
                            { x: bins, y: data.null_rates.std, type: 'bar', name: 'Standard (NoMet)', marker: { color: '#34495e' } },
                            { x: bins, y: data.null_rates.rob, type: 'bar', name: 'Robust (NoMet)', marker: { color: '#2ecc71' } }
                        ]}
                        layout={{ barmode: 'group', height: 300, margin: { l: 50, r: 20, t: 20, b: 40 }, yaxis: { title: '% Null' }, xaxis: { title: 'Length (aa)' } }}
                        useResizeHandler={true} style={{ width: '100%' }}
                        config={{ displayModeBar: false }}
                    />
                </div>
            </div>
        </div>
    );
};

export default LengthChart;
