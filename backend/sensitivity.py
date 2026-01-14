#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SCRIPT: Comprehensive Length & Model Analysis
DESCRIPTION: Explores the interaction between Protein Length, Model Choice, and Met/No-Met data.
INPUT: 2 CSV files (Standard, Robust) containing a 'length' column.
OUTPUT: 1 Multi-panel PNG.
"""

import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# --- CONFIGURATION ---
sns.set_theme(style="whitegrid", context="talk", font_scale=0.9)

PALETTE = {
    "Standard": "#34495e",  # Bleu gris sombre
    "Robust":   "#2ecc71",  # Vert
    "Null":     "#CCCCCC",
    "Globular": "#CAE2FD"
}

def load_and_merge(std_path, rob_path):
    print("Chargement des données...")
    # On charge les colonnes de décision ET de probabilité (on assume prob_globular existe)
    # On charge aussi la longueur
    
    # Lecture dynamique des colonnes pour trouver les probs
    cols_std = pd.read_csv(std_path, nrows=1).columns
    prob_cols = [c for c in cols_std if c.startswith("prob_")]
    
    req_cols = ["seq_id", "length", "decision_orig", "decision_no_met"] + prob_cols
    
    df_std = pd.read_csv(std_path, usecols=req_cols)
    df_rob = pd.read_csv(rob_path, usecols=req_cols)
    
    # Renommage
    df_std = df_std.rename(columns={
        "decision_orig": "Std_Met",
        "decision_no_met": "Std_NoMet"
    })
    
    df_rob = df_rob.rename(columns={
        "decision_orig": "Rob_Met",
        "decision_no_met": "Rob_NoMet"
    })
    
    # Pour les probs, on veut calculer la "Confiance Max" (la prob de la classe choisie)
    # Simplification : On va prendre la probabilité max de la ligne
    # Note: Cela suppose que prob_cols contient toutes les classes.
    
    def get_max_prob(df):
        return df[prob_cols].max(axis=1)

    # Calcul des deltas de confiance (Met - NoMet)
    # On suppose que les probas dans le CSV correspondent à l'inférence "Original" (avec Met)
    # Si ton script précédent a sauvé prob_noMet, utilise-les.
    # Dans le script précédent, on avait 'prob_CLASS' et 'prob_CLASS_noMet'.
    
    # Vérifions si les colonnes noMet existent
    prob_cols_nomet = [c for c in cols_std if "_noMet" in c]
    
    if prob_cols_nomet:
        # Calcul de la perte de confiance moyenne (Moyenne des deltas sur la classe prédite)
        # C'est un peu complexe à vectoriser sans savoir quelle classe est prédite, 
        # on va faire simple : Max(Prob_Met) - Max(Prob_NoMet)
        df_std["Conf_Drop"] = df_std[prob_cols].max(axis=1) - df_std[prob_cols_nomet].max(axis=1)
        df_rob["Conf_Drop"] = df_rob[prob_cols].max(axis=1) - df_rob[prob_cols_nomet].max(axis=1) # Attention, il faut lire rob probs aussi
    else:
        df_std["Conf_Drop"] = 0
        df_rob["Conf_Drop"] = 0
        print("Warning: Probabilités NoMet non trouvées, le Plot 3 sera vide.")

    # Fusion
    merged = pd.merge(df_std[["seq_id", "length", "Std_Met", "Std_NoMet", "Conf_Drop"]], 
                      df_rob[["seq_id", "Rob_Met", "Rob_NoMet", "Conf_Drop"]], 
                      on="seq_id", suffixes=("_Std", "_Rob"))
    
    # Nettoyage longueur (au cas où il y a conflit, on prend celle de gauche)
    merged = merged.rename(columns={"length_x": "length"})
    
    return merged

def create_length_bins(df):
    # Création des bins de longueur
    bins = [20, 30, 40, 50, 60, 80, 105]
    labels = ["20-30", "30-40", "40-50", "50-60", "60-80", "80-105"]
    df["Length_Bin"] = pd.cut(df["length"], bins=bins, labels=labels)
    return df

def plot_analysis(df, output_file):
    fig, axes = plt.subplots(2, 2, figsize=(20, 14))
    plt.subplots_adjust(hspace=0.3, wspace=0.25)

    # --- PLOT 1: INSTABILITY vs LENGTH ---
    # Question: Les petites protéines sont-elles plus instables ?
    df["Unstable_Std"] = df["Std_Met"] != df["Std_NoMet"]
    df["Unstable_Rob"] = df["Rob_Met"] != df["Rob_NoMet"]
    
    # Groupby Bin
    grp = df.groupby("Length_Bin", observed=False)[["Unstable_Std", "Unstable_Rob"]].mean() * 100
    
    grp.plot(kind="line", marker="o", ax=axes[0, 0], color=[PALETTE["Standard"], PALETTE["Robust"]], linewidth=3)
    axes[0, 0].set_title("1. Instabilité vs Longueur de la Protéine", fontweight="bold")
    axes[0, 0].set_ylabel("% de Changement de Classe (Instabilité)")
    axes[0, 0].set_xlabel("Longueur (Acides Aminés)")
    axes[0, 0].grid(True, linestyle="--", alpha=0.7)
    axes[0, 0].legend(["Modèle Standard", "Modèle Robust"])
    
    # --- PLOT 2: RESCUE PROFILE ---
    # Question: Où se situe le "Rescue" (Standard=Null -> Robust=Globular) ?
    # On filtre les cas sauvés
    rescue_mask = (df["Std_NoMet"] == "Null") & (df["Rob_NoMet"] == "globular")
    rescued_df = df[rescue_mask]
    
    if not rescued_df.empty:
        sns.histplot(data=rescued_df, x="length", bins=15, kde=True, ax=axes[0, 1], color="orange")
        axes[0, 1].set_title(f"2. Profil des Protéines 'Sauvées' (n={len(rescued_df)})", fontweight="bold")
        axes[0, 1].set_xlabel("Longueur des Protéines Sauvées")
        axes[0, 1].set_ylabel("Nombre de Séquences")
        # Ajouter une ligne verticale moyenne
        mean_len = rescued_df["length"].mean()
        axes[0, 1].axvline(mean_len, color='red', linestyle='--', label=f"Moyenne: {mean_len:.1f}aa")
        axes[0, 1].legend()
    else:
        axes[0, 1].text(0.5, 0.5, "Pas de 'Rescue' détecté", ha='center')

    # --- PLOT 3: CONFIDENCE DROP vs LENGTH ---
    # Question: Le modèle Standard perd-il plus de confiance sur les petites protéines ?
    # On prépare un dataframe long pour seaborn
    conf_data = pd.DataFrame({
        "Length_Bin": df["Length_Bin"].tolist() + df["Length_Bin"].tolist(),
        "Confidence_Drop": df["Conf_Drop_Std"].tolist() + df["Conf_Drop_Rob"].tolist(),
        "Model": ["Standard"] * len(df) + ["Robust"] * len(df)
    })
    
    sns.boxplot(data=conf_data, x="Length_Bin", y="Confidence_Drop", hue="Model", 
                ax=axes[1, 0], palette={"Standard": PALETTE["Standard"], "Robust": PALETTE["Robust"]}, showfliers=False)
    
    axes[1, 0].set_title("3. Chute de Confiance (Met vs NoMet)", fontweight="bold")
    axes[1, 0].set_ylabel("Delta Probabilité (P_Met - P_NoMet)")
    axes[1, 0].set_xlabel("Longueur")
    # Une ligne à 0
    axes[1, 0].axhline(0, color='black', linestyle='--', alpha=0.5)

    # --- PLOT 4: 'NULL' RATE vs LENGTH (No-Met Data) ---
    # Question: Le modèle Standard met-il tout ce qui est petit dans "Null" ?
    # On calcule le % de Null pour chaque modèle par bin
    
    df["Is_Null_Std"] = df["Std_NoMet"] == "Null"
    df["Is_Null_Rob"] = df["Rob_NoMet"] == "Null"
    
    null_rate = df.groupby("Length_Bin", observed=False)[["Is_Null_Std", "Is_Null_Rob"]].mean() * 100
    
    null_rate.plot(kind="bar", ax=axes[1, 1], color=[PALETTE["Standard"], PALETTE["Robust"]], width=0.8)
    axes[1, 1].set_title("4. Taux de prédiction 'Null' sur données tronquées", fontweight="bold")
    axes[1, 1].set_ylabel("% Classé comme Null")
    axes[1, 1].set_xlabel("Longueur")
    axes[1, 1].legend(["Standard (NoMet)", "Robust (NoMet)"])

    # Titre Global
    plt.suptitle("Impact de la Longueur des Protéines sur la Robustesse des Modèles", fontsize=20, fontweight='bold', y=0.98)
    
    print(f"Sauvegarde dans {output_file}...")
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print("Terminé.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--std", required=True, help="CSV Standard (avec colonne length)")
    parser.add_argument("--rob", required=True, help="CSV Robust (avec colonne length)")
    parser.add_argument("--out", default="length_analysis_dashboard.png", help="Image de sortie")
    args = parser.parse_args()

    df = load_and_merge(args.std, args.rob)
    df = create_length_bins(df)
    plot_analysis(df, args.out)

if __name__ == "__main__":
    main()