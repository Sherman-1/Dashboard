import pandas as pd
import numpy as np
from .constants import PALETTE

class LengthAnalytics:
    def __init__(self, data_manager):
        self.manager = data_manager

    def get_detailed_analysis(self, dataset_type: str):
        """
        Returns data for the 4 panels defined in sensitivity.py
        """
        df = self.manager.get_merged_data(dataset_type)
        if df is None:
            return {"error": "Data not loaded"}
            
        max_len = df['length'].max()
        bins = [20, 30, 40, 50, 60, 80, max(105, max_len + 1)]
        labels = ["20-30", "30-40", "40-50", "50-60", "60-80", "80+"]
        
        df['Length_Bin'] = pd.cut(df['length'], bins=bins, labels=labels)
        df['Length_Bin_Str'] = df['Length_Bin'].astype(str)
        
        # 1. Instability
        df["Unstable_Std"] = df["Std_Met"] != df["Std_NoMet"]
        df["Unstable_Rob"] = df["Rob_Met"] != df["Rob_NoMet"]
        instability = df.groupby("Length_Bin_Str", observed=False)[["Unstable_Std", "Unstable_Rob"]].mean() * 100
        instability = instability.reindex(labels)
        
        # 2. Rescue Profile
        rescue_mask = (df["Std_NoMet"] == "Null") & (df["Rob_NoMet"] == "globular")
        rescued_lengths = df[rescue_mask]['length'].tolist()
        
        # 3. Confidence Drop
        # Identify class columns from PALETTE keys
        # Standard Data (suffix _x), Robust Data (suffix _y)
        classes = [c for c in PALETTE.keys() if c != "Multiple" and c != "Null"] # Null/Multiple usually don't have prob cols? check readme
        # Readme lists: prob_globular, prob_molten, prob_transmembrane, prob_disordered, prob_shuffled*
        # Null is not listed in README prob vars.
        
        prob_cols_std = []
        prob_cols_std_noMet = []
        prob_cols_rob = []
        prob_cols_rob_noMet = []
        
        # We need to find the actual columns in df
        # df columns have _x (Std) and _y (Rob) suffixes appended by merge
        
        for cls in classes:
            # Check for Standard Met
            col_std = f"prob_{cls}_x"
            col_std_nm = f"prob_{cls}_noMet_x"
            # As per Readme: prob_globular, prob_globular_noMet
            
            if col_std in df.columns: prob_cols_std.append(col_std)
            if col_std_nm in df.columns: prob_cols_std_noMet.append(col_std_nm)
            
            col_rob = f"prob_{cls}_y"
            col_rob_nm = f"prob_{cls}_noMet_y"
            
            if col_rob in df.columns: prob_cols_rob.append(col_rob)
            if col_rob_nm in df.columns: prob_cols_rob_noMet.append(col_rob_nm)
            
        std_drops = []
        rob_drops = []
        
        if prob_cols_std and prob_cols_std_noMet:
            # Max Confidence for Met
            conf_met = df[prob_cols_std].max(axis=1)
            conf_nomet = df[prob_cols_std_noMet].max(axis=1)
            df["Conf_Drop_Std"] = conf_met - conf_nomet
            
            # Group by bin and get mean drop (or median?)
            # sensitivity.py used boxplots. Let's send mean and std dev?
            # Or simplified: just mean drop.
            scores = df.groupby("Length_Bin_Str", observed=False)["Conf_Drop_Std"].mean()
            scores = scores.reindex(labels)
            std_drops = scores.fillna(0).tolist()
            
        if prob_cols_rob and prob_cols_rob_noMet:
            conf_met = df[prob_cols_rob].max(axis=1)
            conf_nomet = df[prob_cols_rob_noMet].max(axis=1)
            df["Conf_Drop_Rob"] = conf_met - conf_nomet
            
            scores = df.groupby("Length_Bin_Str", observed=False)["Conf_Drop_Rob"].mean()
            scores = scores.reindex(labels)
            rob_drops = scores.fillna(0).tolist()

        # 4. Null Rate
        df["Is_Null_Std"] = df["Std_NoMet"] == "Null"
        df["Is_Null_Rob"] = df["Rob_NoMet"] == "Null"
        null_rate = df.groupby("Length_Bin_Str", observed=False)[["Is_Null_Std", "Is_Null_Rob"]].mean() * 100
        null_rate = null_rate.reindex(labels)

        return {
            "bins": labels,
            "instability": {
                "std": instability["Unstable_Std"].fillna(0).tolist(),
                "rob": instability["Unstable_Rob"].fillna(0).tolist()
            },
            "rescue_histogram": rescued_lengths,
            "null_rates": {
                "std": null_rate["Is_Null_Std"].fillna(0).tolist(),
                "rob": null_rate["Is_Null_Rob"].fillna(0).tolist()
            },
            "confidence_drops": {
                "std": std_drops,
                "rob": rob_drops
            }
        }
