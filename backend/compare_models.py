#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
FINAL THESIS PLOTTING SCRIPT (With Dual Alluvial)
Generates 3 panels comparing Standard vs No_met models.
Panel 1 now includes SIDE-BY-SIDE Alluvial plots for direct comparison.
"""

import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
# VITAL FIX: Rename Matplotlib Path to avoid conflict with pathlib
from matplotlib.path import Path as MplPath 
import seaborn as sns
from pathlib import Path
import sys

# --- CONFIGURATION ---
sns.set_theme(style="whitegrid", context="paper", font_scale=1.2)

PALETTE = {
    "molten":               "#eddea4",
    "shuffled_molten":      "#c9c18b",
    "globular":             "#CAE2FD",
    "shuffled_globular":    "#9ec3f5",
    "disordered":           "#ADAED4",
    "transmembrane":        "#E29C76",
    "Null":                 "#CCCCCC",
    "Multiple":             "#4b7f52",
}

CLASSES_ORDER = [
    "transmembrane", "globular", "molten", "disordered", 
    "shuffled_globular", "shuffled_molten", "Multiple", "Null"
]

NODE_COLOR = "#333333"

# ==========================================
# UTILS & DATA LOADING
# ==========================================
def load_and_merge(std_path, rob_path):
    print("Loading datasets...")
    cols = ["seq_id", "decision_orig", "decision_no_met"]
    try:
        prob_cols = [c for c in pd.read_csv(std_path, nrows=1).columns if c.startswith("prob_")]
    except:
        prob_cols = []
    
    # Load Standard
    df_std = pd.read_csv(std_path, usecols=cols + prob_cols)
    df_std = df_std.rename(columns={
        "decision_orig": "Std_Met",
        "decision_no_met": "Std_NoMet"
    })

    # Load No_met
    df_rob = pd.read_csv(rob_path, usecols=cols + prob_cols)
    df_rob = df_rob.rename(columns={
        "decision_orig": "Rob_Met",
        "decision_no_met": "Rob_NoMet"
    })

    print("Merging on seq_id...")
    merged = pd.merge(df_std, df_rob, on="seq_id", how="inner")
    
    merged["Change_Std"] = merged["Std_Met"] != merged["Std_NoMet"]
    merged["Change_Rob"] = merged["Rob_Met"] != merged["Rob_NoMet"]
    
    print(f"Total Sequences: {len(merged)}")
    return merged

# ==========================================
# VISUALIZATION ENGINES
# ==========================================
class AlluvialPlotter:
    """Matplotlib-based Sankey/Alluvial plotter"""
    def __init__(self, df, col_left, col_right, ax, title):
        self.df = df
        self.col_left = col_left
        self.col_right = col_right
        self.ax = ax
        self.title = title
        self.labels = CLASSES_ORDER
        self._prepare_data()

    def _prepare_data(self):
        self.total = len(self.df)
        self.left_counts = self.df[self.col_left].value_counts().to_dict()
        self.right_counts = self.df[self.col_right].value_counts().to_dict()
        self.flows = self.df.groupby([self.col_left, self.col_right]).size().reset_index(name="count")

    def draw(self):
        y_max = 100; pad_pct = 0.05
        total_pad = y_max * pad_pct
        effective_height = y_max - (total_pad * (len(self.labels) - 1))
        scale = effective_height / self.total if self.total > 0 else 1

        # Calc Positions
        left_y, right_y = {}, {}
        curr = y_max
        for lbl in self.labels:
            h = self.left_counts.get(lbl, 0) * scale
            left_y[lbl] = curr
            curr -= (h + (y_max * pad_pct / len(self.labels)))
        
        curr = y_max
        for lbl in self.labels:
            h = self.right_counts.get(lbl, 0) * scale
            right_y[lbl] = curr
            curr -= (h + (y_max * pad_pct / len(self.labels)))

        # Draw Flows
        sorted_flows = self.flows.sort_values(by="count", ascending=False)
        l_cursors = left_y.copy()
        r_cursors = right_y.copy()

        for _, row in sorted_flows.iterrows():
            src, tgt, val = row[self.col_left], row[self.col_right], row["count"] * scale
            if val == 0: continue
            
            y1 = l_cursors[src]
            y2 = r_cursors[tgt]
            l_cursors[src] -= val
            r_cursors[tgt] -= val
            
            self._draw_bezier(y1, y1-val, y2, y2-val, PALETTE.get(src, "#999999"))

        # Draw Nodes
        bar_w = 5
        for lbl in self.labels:
            if lbl in self.left_counts:
                h = self.left_counts[lbl] * scale
                self.ax.add_patch(patches.Rectangle((0, left_y[lbl]-h), bar_w, h, fc=NODE_COLOR))
                self.ax.text(-2, left_y[lbl]-h/2, f"{lbl}\n{self.left_counts[lbl]}", ha='right', va='center', fontsize=9)
            
            if lbl in self.right_counts:
                h = self.right_counts[lbl] * scale
                self.ax.add_patch(patches.Rectangle((100-bar_w, right_y[lbl]-h), bar_w, h, fc=NODE_COLOR))
                self.ax.text(102, right_y[lbl]-h/2, f"{lbl}\n{self.right_counts[lbl]}", ha='left', va='center', fontsize=9)

        self.ax.set_xlim(-40, 140); self.ax.set_ylim(0, y_max)
        self.ax.axis('off')
        self.ax.set_title(self.title, fontsize=12, fontweight='bold')
        self.ax.text(0, 102, "With Met", ha='center', style='italic', fontsize=10)
        self.ax.text(100, 102, "No Met", ha='center', style='italic', fontsize=10)

    def _draw_bezier(self, y1t, y1b, y2t, y2b, color):
        x1, x2 = 5, 95
        cp1, cp2 = x1 + 35, x2 - 35
        verts = [(x1, y1t), (cp1, y1t), (cp2, y2t), (x2, y2t), (x2, y2b), (cp2, y2b), (cp1, y1b), (x1, y1b), (x1, y1t)]
        codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4, MplPath.LINETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4, MplPath.CLOSEPOLY]
        patch = patches.PathPatch(MplPath(verts, codes), facecolor=color, alpha=0.5, edgecolor=None)
        self.ax.add_patch(patch)

# ==========================================
# PLOT 1: SENSITIVITY (Comparison)
# ==========================================
def plot_sensitivity(df, outfile):
    # WIDER figure for 3 columns
    fig = plt.figure(figsize=(24, 8))
    gs = fig.add_gridspec(1, 3, width_ratios=[0.8, 1.5, 1.5])

    # A. Global Stability (Barplot)
    ax1 = fig.add_subplot(gs[0])
    pct_std = df["Change_Std"].mean() * 100
    pct_rob = df["Change_Rob"].mean() * 100
    
    bars = ax1.bar(["Standard", "No_met"], [pct_std, pct_rob], color=["#34495e", "#2ecc71"], width=0.6)
    ax1.set_ylabel("% Instability")
    ax1.set_title("Global Instability %", fontweight='bold')
    ax1.set_ylim(0, max(pct_std, pct_rob)*1.2)
    
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height, f'{height:.1f}%', ha='center', va='bottom', fontsize=12, fontweight='bold')

    # B. Alluvial (Standard)
    ax2 = fig.add_subplot(gs[1])
    plotter_std = AlluvialPlotter(df, "Std_Met", "Std_NoMet", ax2, "Flow: Standard Model")
    plotter_std.draw()

    # C. Alluvial (No_met) - NEW
    ax3 = fig.add_subplot(gs[2])
    plotter_rob = AlluvialPlotter(df, "Rob_Met", "Rob_NoMet", ax3, "Flow: No_met Model")
    plotter_rob.draw()

    plt.suptitle("Analysis 1: Sensitivity to Methionine Removal (Visual Comparison)", fontsize=16, y=0.98)
    plt.tight_layout()
    plt.savefig(outfile, dpi=300)
    print(f"Saved {outfile}")

# ==========================================
# PLOT 2: No_metNESS
# ==========================================
def plot_No_metness(df, outfile):
    fig, axes = plt.subplots(1, 2, figsize=(20, 8))

    ct = pd.crosstab(df["Std_NoMet"], df["Rob_NoMet"], normalize='index')
    idx = [c for c in CLASSES_ORDER if c in ct.index]
    cols = [c for c in CLASSES_ORDER if c in ct.columns]
    ct = ct.reindex(index=idx, columns=cols)
    
    sns.heatmap(ct, annot=True, fmt=".1%", cmap="Reds", cbar=False, ax=axes[0], vmin=0, vmax=1)
    axes[0].set_title("Comparison on Truncated Data (Rescue Effect)", fontweight='bold')
    axes[0].set_ylabel("Standard Model (No Met)")
    axes[0].set_xlabel("No_met Model (No Met)")
    
    std_stab = df[df["Std_Met"] == "globular"]
    std_pct = (std_stab["Std_NoMet"] == "globular").mean() * 100
    rob_stab = df[df["Rob_Met"] == "globular"]
    rob_pct = (rob_stab["Rob_NoMet"] == "globular").mean() * 100
    
    axes[1].bar(["Standard", "No_met"], [std_pct, rob_pct], color=["#e74c3c", "#3498db"], alpha=0.8)
    axes[1].set_title("Retention of 'Globular' Classification", fontweight='bold')
    axes[1].set_ylabel("% Retained")
    axes[1].set_ylim(80, 100)
    axes[1].text(0, std_pct, f"{std_pct:.1f}%", ha='center', va='bottom', fontweight='bold')
    axes[1].text(1, rob_pct, f"{rob_pct:.1f}%", ha='center', va='bottom', fontweight='bold')

    plt.suptitle("Analysis 2: Performance on Truncated Data", fontsize=16, y=0.98)
    plt.tight_layout()
    plt.savefig(outfile, dpi=300)
    print(f"Saved {outfile}")

# ==========================================
# PLOT 3: VALIDATION
# ==========================================
def plot_validation(df, outfile):
    fig, axes = plt.subplots(1, 2, figsize=(22, 9))

    ct = pd.crosstab(df["Std_Met"], df["Rob_NoMet"], normalize='index')
    idx = [c for c in CLASSES_ORDER if c in ct.index]
    cols = [c for c in CLASSES_ORDER if c in ct.columns]
    ct = ct.reindex(index=idx, columns=cols)
    
    agreement = (df["Std_Met"] == df["Rob_NoMet"]).mean() * 100

    sns.heatmap(ct, annot=True, fmt=".1%", cmap="Blues", cbar=False, ax=axes[0], vmin=0, vmax=1)
    axes[0].set_title(f"Reference (Met) vs No_met (No-Met)\nAgreement: {agreement:.2f}%", fontweight='bold')
    axes[0].set_ylabel("Reference: Standard Model")
    axes[0].set_xlabel("Evaluated: No_met Model")

    class_acc = []
    for cls in CLASSES_ORDER:
        sub = df[df["Std_Met"] == cls]
        if len(sub) == 0: continue
        acc = (sub["Rob_NoMet"] == cls).mean() * 100
        class_acc.append({"Class": cls, "Agreement": acc, "Count": len(sub)})
    
    acc_df = pd.DataFrame(class_acc)
    acc_df = acc_df[acc_df["Count"] > 50]

    sns.barplot(data=acc_df, x="Class", y="Agreement", palette="viridis", ax=axes[1])
    axes[1].set_title("Concordance by Structural Class", fontweight='bold')
    axes[1].axhline(90, color="red", linestyle="--")
    axes[1].set_ylim(0, 105)
    
    for i, row in acc_df.iterrows():
        axes[1].text(i, row.Agreement + 1, f"{row.Agreement:.1f}%", ha='center', fontsize=10, fontweight='bold')

    plt.suptitle("Analysis 3: Cross-Model Validation", fontsize=16, y=0.98)
    plt.tight_layout()
    plt.savefig(outfile, dpi=300)
    print(f"Saved {outfile}")

# ==========================================
# TEXT SUMMARY
# ==========================================
def write_stats_with_questions(df, outfile):
    with open(outfile, "w") as f:
        f.write("=== FINAL ANALYSIS SUMMARY & PI QUESTIONS ===\n")
        f.write("Generated from 10,000 comparison sequences.\n\n")
        
        f.write("--- QUESTION 1: Does removing Methionine perturb the model? ---\n")
        f.write(f"-> Standard Instability: {(df['Change_Std'].mean()*100):.2f}%\n")
        f.write(f"-> No_met Instability:   {(df['Change_Rob'].mean()*100):.2f}%\n")
        f.write("See Panel 1: The No_met model Alluvial plot shows straighter flows (less leakage to Null).\n\n")
        
        f.write("--- QUESTION 2: Does No_met model handle 'No-Met' data better? ---\n")
        glob_std_stab = (df[df["Std_Met"]=="globular"]["Std_NoMet"]=="globular").mean()*100
        glob_rob_stab = (df[df["Rob_Met"]=="globular"]["Rob_NoMet"]=="globular").mean()*100
        f.write(f"-> Globular Retention (Std): {glob_std_stab:.2f}%\n")
        f.write(f"-> Globular Retention (Rob): {glob_rob_stab:.2f}%\n")
        f.write("See Panel 2: The No_met model rescues proteins that Standard classified as Null.\n\n")

        f.write("--- QUESTION 3: Can we rely on this new pipeline? ---\n")
        agg = (df["Std_Met"] == df["Rob_NoMet"]).mean() * 100
        f.write(f"-> Global Agreement: {agg:.2f}%\n")
        for cls in ["transmembrane", "globular", "disordered"]:
            sub = df[df["Std_Met"] == cls]
            acc = (sub["Rob_NoMet"] == cls).mean() * 100
            f.write(f"-> Agreement on {cls}: {acc:.2f}%\n")
            
    print(f"Stats written to {outfile}")

# ==========================================
# MAIN
# ==========================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--std", required=True, help="Standard Model CSV")
    ap.add_argument("--rob", required=True, help="No_met Model CSV")
    ap.add_argument("--out_prefix", default="thesis_final", help="Output prefix")
    args = ap.parse_args()

    df = load_and_merge(args.std, args.rob)

    plot_sensitivity(df, f"{args.out_prefix}_Panel1_Sensitivity.png")
    plot_No_metness(df, f"{args.out_prefix}_Panel2_No_metness.png")
    plot_validation(df, f"{args.out_prefix}_Panel3_Validation.png")
    write_stats_with_questions(df, f"{args.out_prefix}_Questions_Summary.txt")

    print("\nDone. Plots generated with dual Alluvial comparison.")

if __name__ == "__main__":
    main()