import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from analysis_engine.flow_analytics import FlowAnalytics
from analysis_engine.length_analytics import LengthAnalytics

class DataManager:
    def __init__(self):
        self.data: Dict[str, pd.DataFrame] = {}
        # Expected keys: 'canonical_standard', 'canonical_robust', 'iorfs_standard', 'iorfs_robust'
        self.flow_engine = FlowAnalytics(self)
        self.length_engine = LengthAnalytics(self)

    def load_data(self, files: Dict[str, pd.DataFrame]):
        """
        Loads the 4 dataframes into the manager.
        files keys should probably be: 'Canonical_Standard', 'Canonical_Robust', 'iORFs_Standard', 'iORFs_Robust'
        """
        self.data = files
        
    def get_merged_data(self, dataset_type: str) -> Optional[pd.DataFrame]:
        """
        Helper to merge Standard and Robust for a given type (Canonical or iORFs).
        Renames columns to 'Std_Met', 'Std_NoMet', 'Rob_Met', 'Rob_NoMet'.
        """
        key_std = f"{dataset_type}_Standard"
        key_rob = f"{dataset_type}_Robust"
        
        if key_std not in self.data or key_rob not in self.data:
            return None
            
        df_std = self.data[key_std].copy()
        df_rob = self.data[key_rob].copy()
        
        # Pre-process Standard
        rename_std = {
            "decision_orig": "Std_Met",
            "decision_no_met": "Std_NoMet",
            # Rename probs if needed, but keeping them as is might be safer unless collision
        }
        df_std = df_std.rename(columns=rename_std)
        
        # Pre-process Robust
        rename_rob = {
            "decision_orig": "Rob_Met",
            "decision_no_met": "Rob_NoMet",
            "length": "length_rob_check" # Rename length to avoid collision
        }
        df_rob = df_rob.rename(columns=rename_rob)
        
        # Merge
        merged = pd.merge(df_std, df_rob, on="seq_id", how="inner")
        
        return merged

    # --- Delegates to Engines ---
    def get_flow_analysis(self, dataset_type: str):
        return self.flow_engine.get_alluvials(dataset_type)
        
    def get_length_analysis_detailed(self, dataset_type: str):
        return self.length_engine.get_detailed_analysis(dataset_type)

    # --- Legacy / Simple endpoints (kept for compatibility or simpler views) ---
    def get_sensitivity_stats(self, dataset_type: str):
        # ... logic ...
        # For now, let's just use the flow engine which is more comprehensive
        # But front end expects specific format.
        # Let's keep the old method for "Sensitivity Baseline" tab 
        # OR update the frontend to use the new rich data?
        # The user wants "implement these NEW viz".
        # So we should probably expose the new data.
        # But to avoid breaking existing tabs immediately, let's keep basic stats.
        
        key_std = f"{dataset_type}_Standard"
        if key_std not in self.data: return {"error": "Data not loaded"}
        df = self.data[key_std]
        total = len(df)
        changes = df[df['decision_orig'] != df['decision_no_met']]
        crosstab = pd.crosstab(df['decision_orig'], df['decision_no_met'])
        
        return {
             "total_sequences": total,
             "sensitivity_rate": (len(changes)/total)*100 if total else 0,
             "transitions": crosstab.to_dict(),
             "raw_changes": len(changes)
        }

    def get_rescue_analytics(self, dataset_type: str):
        # Legacy
        key_std = f"{dataset_type}_Standard"
        key_rob = f"{dataset_type}_Robust"
        if key_std not in self.data: return {"error": "Data not loaded"}
        
        df_std = self.data[key_std].set_index('seq_id')
        df_rob = self.data[key_rob].set_index('seq_id')
        merged = df_std.join(df_rob, lsuffix='_std', rsuffix='_rob')
        crosstab = pd.crosstab(merged['decision_no_met_std'], merged['decision_no_met_rob'])
        return {
            "confusion_matrix": crosstab.to_dict(),
            "x_labels": crosstab.columns.tolist(),
            "y_labels": crosstab.index.tolist(),
            "z_values": crosstab.values.tolist()
        }

manager = DataManager()
