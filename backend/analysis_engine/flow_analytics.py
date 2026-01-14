import pandas as pd
from typing import Dict, List, Any
from .constants import get_color

# Palette for frontend consistency if needed
# CLASSES_ORDER = ["transmembrane", "globular", "molten", "disordered", "shuffled_globular", "shuffled_molten", "Multiple", "Null"]

def compute_flows(df: pd.DataFrame, source_col: str, target_col: str) -> Dict[str, Any]:
    """
    Computes Source -> Target flows for Sankey Diagrams.
    Separates Left (Source) and Right (Target) nodes to ensure a straight flow (bipartite graph)
    instead of loops.
    """
    # Group and count flows
    flows = df.groupby([source_col, target_col]).size().reset_index(name="count")
    
    # Identify unique classes for Source (Left) and Target (Right)
    src_labels = sorted(df[source_col].unique().tolist())
    tgt_labels = sorted(df[target_col].unique().tolist())
    
    # Create distinct Node Indices for Left and Right layers
    # Nodes 0..N-1 : Source
    # Nodes N..N+M-1 : Target
    node_labels = src_labels + tgt_labels
    
    src_map = {label: i for i, label in enumerate(src_labels)}
    offset = len(src_labels)
    tgt_map = {label: i + offset for i, label in enumerate(tgt_labels)}
    
    links = []
    link_colors = []
    
    for _, row in flows.iterrows():
        s_label = row[source_col]
        t_label = row[target_col]
        val = row['count']
        
        links.append({
            'source': src_map[s_label],
            'target': tgt_map[t_label],
            'value': int(val)
        })
        # Link color = Source node color (with some opacity if possible, but hex here)
        link_colors.append(get_color(s_label))

    # Generate Node Colors
    node_colors = [get_color(lbl) for lbl in node_labels]

    return {
        "flows": links,      
        "nodes": node_labels,
        "node_colors": node_colors,
        "link_colors": link_colors
    }

class FlowAnalytics:
    def __init__(self, data_manager):
        self.manager = data_manager

    def get_alluvials(self, dataset_type: str):
        """
        Returns data for the 4 Alluvial Plots defined in alu.py
        1. Standard Stability: Std_Met -> Std_NoMet
        2. Robust Stability: Rob_Met -> Rob_NoMet
        3. Cross-Model Agreement: Std_Met -> Rob_Met
        4. Rescue Effect: Std_NoMet -> Rob_NoMet
        """
        # Get Merged Data
        df = self.manager.get_merged_data(dataset_type)
        if df is None:
            return {"error": "Data not loaded"}

        return {
            "standard_stability": compute_flows(df, "Std_Met", "Std_NoMet"),
            "robust_stability": compute_flows(df, "Rob_Met", "Rob_NoMet"),
            "cross_model_agreement": compute_flows(df, "Std_Met", "Rob_Met"),
            "rescue_effect": compute_flows(df, "Std_NoMet", "Rob_NoMet"),
            "instability_stats": {
                "std_instability_pct": float((df["Std_Met"] != df["Std_NoMet"]).mean() * 100),
                "rob_instability_pct": float((df["Rob_Met"] != df["Rob_NoMet"]).mean() * 100)
            }
        }
