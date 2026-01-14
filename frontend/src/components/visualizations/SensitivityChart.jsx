import React, { useEffect, useState } from 'react';
import Plot from 'react-plotly.js';
import { api } from '../../api';
import InfoTooltip from '../ui/InfoTooltip';

/* 
 * Plot Explanations (from alu.py and compare_models.py):
 * 
 * 1. Standard Stability: Does the Standard model change its prediction when Methionine is removed?
 *    - Question: Is the Standard model stable? (Answer: NO, many classifications leak to Null)
 * 
 * 2. Robust Stability: Does the Robust (No_met) model change its prediction?
 *    - Question: Is the Robust model stable? (Answer: YES, it was trained on data without Met)
 * 
 * 3. Cross-Model Agreement: Do both models agree on normal (Met) data?
 *    - Question: Can we trust the Robust model on complete sequences?
 * 
 * 4. Rescue Effect: What happens when Standard fails on truncated data?
 *    - Question: Does the Robust model "rescue" proteins misclassified as Null by Standard?
 */

const PLOT_INFO = {
    standard_stability: "Measures how stable the Standard model's predictions are when the initiator Methionine is removed. High instability (many crossed lines) indicates sensitivity to Met removal.",
    robust_stability: "Measures how stable the Robust model's predictions are. Since it was trained on Met-truncated data, it should show straighter flows (more stable).",
    cross_model_agreement: "Compares the two models on complete (Met) sequences. Straight diagonal flows indicate they agree; off-diagonal flows indicate disagreement.",
    rescue_effect: "Shows the 'rescue' phenomenon: proteins classified as 'Null' by Standard (uninterpretable) but correctly classified by Robust. Diagonal = agreement, Off-diagonal = rescue."
};

const SensitivityChart = ({ datasetType }) => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            try {
                const res = await api.getFlowAnalysis(datasetType);
                setData(res);
            } catch (err) {
                console.error("Failed to fetch flow analysis", err);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [datasetType]);

    if (loading) return <div className="p-8 text-center text-slate-500">Loading Flow Data...</div>;
    if (!data) return <div className="p-8 text-center text-slate-500">No data available</div>;

    const renderSankey = (flowData, title, subtitle, infoKey) => {
        if (!flowData || !flowData.flows) return null;

        return (
            <div className="flex flex-col h-full">
                <div className="mb-2">
                    <div className="flex items-center">
                        <h4 className="font-semibold text-slate-800">{title}</h4>
                        <InfoTooltip text={PLOT_INFO[infoKey]} />
                    </div>
                    <p className="text-xs text-slate-500 italic">{subtitle}</p>
                </div>
                <Plot
                    data={[
                        {
                            type: "sankey",
                            orientation: "h",
                            node: {
                                pad: 15,
                                thickness: 20,
                                line: { color: "black", width: 0.5 },
                                label: flowData.nodes,
                                color: flowData.node_colors || undefined
                            },
                            link: {
                                source: flowData.flows.map(l => l.source),
                                target: flowData.flows.map(l => l.target),
                                value: flowData.flows.map(l => l.value),
                                color: flowData.link_colors || undefined
                            }
                        }
                    ]}
                    layout={{
                        font: { size: 10 },
                        height: 350,
                        margin: { l: 10, r: 10, t: 10, b: 10 }
                    }}
                    useResizeHandler={true}
                    style={{ width: "100%", height: "100%" }}
                    config={{ displayModeBar: false }}
                />
            </div>
        );
    };

    return (
        <div className="space-y-8">
            {/* Global Stats Card */}
            <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-100">
                <div className="flex items-center mb-2">
                    <h3 className="text-lg font-semibold text-slate-800">Model Comparison (Instability)</h3>
                    <InfoTooltip text="Instability measures how often a model changes its structural classification when the initiator Methionine is removed. Lower is better." />
                </div>
                <p className="text-xs text-slate-500 mb-4">Percentage of sequences whose classification changes when Met is removed</p>
                <div className="flex gap-4">
                    <div className="flex-1 p-4 bg-slate-50 rounded text-center">
                        <span className="block text-2xl font-bold text-slate-700">{data.instability_stats.std_instability_pct.toFixed(2)}%</span>
                        <span className="text-sm text-slate-500">Standard Instability</span>
                    </div>
                    <div className="flex-1 p-4 bg-green-50 rounded text-center">
                        <span className="block text-2xl font-bold text-green-700">{data.instability_stats.rob_instability_pct.toFixed(2)}%</span>
                        <span className="text-sm text-green-500">Robust Instability</span>
                    </div>
                </div>
            </div>

            {/* Flow Diagrams Grid */}
            <div className="grid grid-cols-2 gap-6">
                <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-100">
                    {renderSankey(data.standard_stability, "Standard Model Flow", "Met → NoMet prediction changes", "standard_stability")}
                </div>
                <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-100">
                    {renderSankey(data.robust_stability, "Robust Model Flow", "Met → NoMet prediction changes", "robust_stability")}
                </div>
            </div>

            <div className="grid grid-cols-2 gap-6">
                <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-100">
                    {renderSankey(data.cross_model_agreement, "Cross-Model Agreement", "Standard (Met) → Robust (Met)", "cross_model_agreement")}
                </div>
                <div className="bg-white p-4 rounded-xl shadow-sm border border-slate-100">
                    {renderSankey(data.rescue_effect, "Rescue Effect", "Standard (NoMet) → Robust (NoMet)", "rescue_effect")}
                </div>
            </div>
        </div>
    );
};

export default SensitivityChart;
