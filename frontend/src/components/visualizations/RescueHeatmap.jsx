import React, { useEffect, useState } from 'react';
import Plot from 'react-plotly.js';
import { api } from '../../api';
import InfoTooltip from '../ui/InfoTooltip';

/*
 * Rescue Analysis Philosophy (from compare_models.py):
 * 
 * This heatmap compares how the Standard and Robust models classify proteins
 * AFTER Methionine removal (NoMet data).
 * 
 * The "Rescue Effect":
 * - When Standard model sees truncated (NoMet) data, it often classifies proteins as "Null"
 *   (meaning it can't make a confident prediction).
 * - The Robust model, trained on NoMet data, can often correctly classify these same proteins.
 * - Off-diagonal cells (especially Null → Globular) represent "rescued" proteins.
 * 
 * Why it matters:
 * Many microproteins naturally lack canonical start codons, making them appear
 * "Met-truncated" to standard models. A robust model that handles this gracefully
 * is essential for accurate microprotein annotation.
 */

const RESCUE_INFO = "This confusion matrix compares Standard vs Robust model predictions on Met-truncated data. " +
    "Off-diagonal entries show disagreements. The 'Null' row shows proteins the Standard model couldn't classify, " +
    "but the Robust model successfully annotated (the 'Rescue Effect').";

const RescueHeatmap = ({ datasetType }) => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            try {
                const res = await api.getRescueMatrix(datasetType);
                setData(res);
            } catch (err) {
                console.error("Failed to fetch rescue matrix", err);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [datasetType]);

    if (loading) return <div className="p-8 text-center text-slate-500">Loading Rescue Data...</div>;
    if (!data) return <div className="p-8 text-center text-slate-500">No data available</div>;

    return (
        <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-100">
            <div className="flex items-center mb-1">
                <h3 className="text-lg font-semibold text-slate-800">Rescue Analysis</h3>
                <InfoTooltip text={RESCUE_INFO} />
            </div>
            <p className="text-slate-500 mb-4 text-sm">
                Confusion matrix comparing Standard Model (NoMet) vs Robust Model (NoMet).
            </p>
            <p className="text-xs text-slate-400 mb-6 italic">
                <strong>Rescue</strong> = Standard fails (Null) but Robust succeeds (Structured class).
                Look at the "Null" row to see how many proteins were rescued.
            </p>

            <Plot
                data={[
                    {
                        z: data.z_values,
                        x: data.x_labels,
                        y: data.y_labels,
                        type: 'heatmap',
                        colorscale: 'Blues',
                        hoverongaps: false,
                        hovertemplate: 'Standard: %{y}<br>Robust: %{x}<br>Count: %{z}<extra></extra>'
                    }
                ]}
                layout={{
                    title: {
                        text: 'Standard (NoMet) vs Robust (NoMet)',
                        font: { size: 14 }
                    },
                    xaxis: { title: 'Robust Model Prediction', tickangle: 45 },
                    yaxis: { title: 'Standard Model Prediction' },
                    width: 700,
                    height: 600,
                    margin: { l: 120, r: 40, t: 60, b: 120 }
                }}
                useResizeHandler={true}
                style={{ width: "100%", height: "100%" }}
            />
        </div>
    );
};

export default RescueHeatmap;
