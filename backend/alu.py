#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SCRIPT: Matrice Alluvial 2x2
DESCRIPTION: Génère les 4 comparaisons de flux possibles entre deux modèles (Standard vs Robust).
INPUT: 2 fichiers CSV (Standard, Robust).
OUTPUT: 1 image PNG (4 Alluvial Plots).
"""

import argparse
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.path import Path as MplPath
import seaborn as sns

# --- CONFIGURATION VISUELLE ---
sns.set_theme(style="white", context="talk")

# Palette de couleurs (cohérente avec tes précédents plots)
PALETTE = {
    "molten":               "#eddea4",
    "shuffled_molten":      "#c9c18b",
    "globular":             "#CAE2FD",
    "shuffled_globular":    "#9ec3f5",
    "disordered":           "#ADAED4",
    "transmembrane":        "#E29C76",
    "Null":                 "#DDDDDD",  # Gris clair pour Null
    "Multiple":             "#4b7f52",
}

# Ordre d'affichage vertical des classes
CLASSES_ORDER = [
    "transmembrane", "globular", "molten", "disordered", 
    "shuffled_globular", "shuffled_molten", "Multiple", "Null"
]

NODE_COLOR = "#333333" # Couleur des barres verticales

# ==========================================
# 1. CHARGEMENT DES DONNÉES
# ==========================================
def load_data(std_path, path):
    print("--- Chargement des fichiers ---")
    cols = ["seq_id", "decision_orig", "decision_no_met"]
    
    # Lecture
    df_std = pd.read_csv(std_path, usecols=cols)
    df_rob = pd.read_csv(path, usecols=cols)
    
    # Renommage explicite
    # Standard Model
    df_std = df_std.rename(columns={
        "decision_orig": "Std_Met",
        "decision_no_met": "Std_NoMet"
    })
    
    # Robust Model
    df_rob = df_rob.rename(columns={
        "decision_orig": "Met",
        "decision_no_met": "NoMet"
    })
    
    # Fusion
    print("Fusion des données sur seq_id...")
    merged = pd.merge(df_std, df_rob, on="seq_id", how="inner")
    print(f"-> {len(merged)} séquences communes prêtes pour analyse.")
    return merged

# ==========================================
# 2. MOTEUR ALLUVIAL (BEZIER)
# ==========================================
class AlluvialPlotter:
    def __init__(self, df, col_left, col_right, ax, title, label_left, label_right):
        self.df = df
        self.col_left = col_left
        self.col_right = col_right
        self.ax = ax
        self.title = title
        self.label_left = label_left
        self.label_right = label_right
        self.labels = CLASSES_ORDER
        self._prepare_data()

    def _prepare_data(self):
        self.total = len(self.df)
        # Compte des classes
        self.left_counts = self.df[self.col_left].value_counts().to_dict()
        self.right_counts = self.df[self.col_right].value_counts().to_dict()
        # Flux (Source -> Target -> Count)
        self.flows = self.df.groupby([self.col_left, self.col_right]).size().reset_index(name="count")

    def draw(self):
        y_max = 100
        pad_pct = 0.05
        total_pad = y_max * pad_pct
        # Espace vertical effectif pour les barres
        effective_height = y_max - (total_pad * (len(self.labels) - 1))
        scale = effective_height / self.total if self.total > 0 else 1

        # Calcul des positions Y pour chaque classe (Gauche et Droite)
        left_y, right_y = {}, {}
        
        # Positionnement Gauche
        curr = y_max
        for lbl in self.labels:
            h = self.left_counts.get(lbl, 0) * scale
            left_y[lbl] = curr
            # Espace après la barre
            curr -= (h + (y_max * pad_pct / len(self.labels)))
        
        # Positionnement Droite
        curr = y_max
        for lbl in self.labels:
            h = self.right_counts.get(lbl, 0) * scale
            right_y[lbl] = curr
            curr -= (h + (y_max * pad_pct / len(self.labels)))

        # 1. DESSINER LES FLUX (Courbes de Bezier)
        # On trie pour dessiner les gros flux d'abord ou l'inverse selon préférence
        # Ici on trie par taille décroissante pour que les petits flux soient visibles par dessus si besoin
        sorted_flows = self.flows.sort_values(by="count", ascending=False)
        
        # Curseurs temporaires pour empiler les flux au sein d'une barre
        l_cursors = left_y.copy()
        r_cursors = right_y.copy()

        for _, row in sorted_flows.iterrows():
            src, tgt, val = row[self.col_left], row[self.col_right], row["count"] * scale
            if val == 0: continue
            
            # Coordonnées haut/bas du flux
            y1_top = l_cursors[src]
            y1_bot = l_cursors[src] - val
            y2_top = r_cursors[tgt]
            y2_bot = r_cursors[tgt] - val
            
            # Mise à jour des curseurs
            l_cursors[src] -= val
            r_cursors[tgt] -= val
            
            # Couleur du flux = couleur de la source
            color = PALETTE.get(src, "#999999")
            self._draw_bezier(y1_top, y1_bot, y2_top, y2_bot, color)

        # 2. DESSINER LES BARRES (NOEUDS)
        bar_w = 5 # Largeur des barres verticales
        for lbl in self.labels:
            # Gauche
            if lbl in self.left_counts and self.left_counts[lbl] > 0:
                h = self.left_counts[lbl] * scale
                y_pos = left_y[lbl]
                rect = patches.Rectangle((0, y_pos-h), bar_w, h, fc=NODE_COLOR)
                self.ax.add_patch(rect)
                # Label texte (seulement si > 1% du total pour ne pas surcharger)
                if self.left_counts[lbl] > self.total * 0.01:
                    self.ax.text(-2, y_pos-h/2, f"{lbl}\n{self.left_counts[lbl]}", 
                                 ha='right', va='center', fontsize=9, fontweight='bold')
            
            # Droite
            if lbl in self.right_counts and self.right_counts[lbl] > 0:
                h = self.right_counts[lbl] * scale
                y_pos = right_y[lbl]
                rect = patches.Rectangle((100-bar_w, y_pos-h), bar_w, h, fc=NODE_COLOR)
                self.ax.add_patch(rect)
                if self.right_counts[lbl] > self.total * 0.01:
                    self.ax.text(102, y_pos-h/2, f"{lbl}\n{self.right_counts[lbl]}", 
                                 ha='left', va='center', fontsize=9, fontweight='bold')

        # Finitions
        self.ax.set_xlim(-40, 140)
        self.ax.set_ylim(0, y_max)
        self.ax.axis('off')
        self.ax.set_title(self.title, fontsize=14, fontweight='bold', pad=20)
        
        # Sous-titres colonnes
        self.ax.text(2.5, 105, self.label_left, ha='center', style='italic', fontsize=11, color="#555555")
        self.ax.text(97.5, 105, self.label_right, ha='center', style='italic', fontsize=11, color="#555555")

    def _draw_bezier(self, y1t, y1b, y2t, y2b, color):
        x1, x2 = 5, 95 # Connexion entre les barres intérieures
        # Points de contrôle pour la courbure (S-shape)
        cp1_x, cp2_x = x1 + 40, x2 - 40
        
        verts = [
            (x1, y1t),          # Start Top
            (cp1_x, y1t),       # CP1 Top
            (cp2_x, y2t),       # CP2 Top
            (x2, y2t),          # End Top
            (x2, y2b),          # End Bottom
            (cp2_x, y2b),       # CP2 Bottom
            (cp1_x, y1b),       # CP1 Bottom
            (x1, y1b),          # Start Bottom
            (x1, y1t)           # Close
        ]
        
        codes = [
            MplPath.MOVETO,
            MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
            MplPath.LINETO,
            MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
            MplPath.CLOSEPOLY
        ]
        
        path = MplPath(verts, codes)
        # Alpha modéré pour voir les croisements
        patch = patches.PathPatch(path, facecolor=color, alpha=0.5, edgecolor=None)
        self.ax.add_patch(patch)

# ==========================================
# 3. MAIN PLOTTING ROUTINE
# ==========================================
def main():
    parser = argparse.ArgumentParser(description="Génère 4 Alluvial Plots.")
    parser.add_argument("--std", required=True, help="CSV Modèle Standard")
    parser.add_argument("--rob", required=True, help="CSV Modèle Robust")
    parser.add_argument("--output", default="Alluvial_Matrix_4x4.png", help="Fichier de sortie")
    args = parser.parse_args()

    # 1. Load
    df = load_data(args.std, args.rob)

    # 2. Setup Figure (2x2 Grid)
    print("Génération des graphiques...")
    fig, axes = plt.subplots(2, 2, figsize=(26, 18))
    plt.subplots_adjust(wspace=0.4, hspace=0.3)

    # --- PLOT 1: Internal Stability STANDARD (Haut-Gauche) ---
    # Question: Est-ce que le standard est stable ? (NON)
    p1 = AlluvialPlotter(
        df, "Std_Met", "Std_NoMet", axes[0, 0], 
        "Modèle Standard",
        "Avec Met", "Sans Met"
    )
    p1.draw()

    # --- PLOT 2: Internal Stability ROBUST (Haut-Droite) ---
    # Question: Est-ce que le robust est stable ? (OUI)
    p2 = AlluvialPlotter(
        df, "Met", "NoMet", axes[0, 1],
        "Modèle No_met",
        "Avec Met", "Sans Met"
    )
    p2.draw()

    # --- PLOT 3: Cross-Model Check (Bas-Gauche) ---
    # Question: Sont-ils d'accord sur les données normales ? (OUI)
    p3 = AlluvialPlotter(
        df, "Std_Met", "Met", axes[1, 0],
        "Données avec Met",
        "Mod. Std.", "Mod. No Met"
    )
    p3.draw()

    # --- PLOT 4: Rescue Effect (Bas-Droite) ---
    # Question: Que fait le Robust quand le Standard voit 'Null' sans Met ? (RESCUE)
    p4 = AlluvialPlotter(
        df, "Std_NoMet", "NoMet", axes[1, 1],
        "Données sans met",
        "Mod. Std.", "Mod. No Met"
    )
    p4.draw()

    # Titre Global
    plt.suptitle("Analyse Complète des Flux de Classification\nStandard vs Robust", fontsize=24, fontweight='bold', y=0.96)
    
    # Save
    print(f"Sauvegarde dans {args.output}...")
    plt.savefig(args.output, dpi=300, bbox_inches='tight')
    print("Terminé.")

if __name__ == "__main__":
    main()