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

def get_color(label: str) -> str:
    return PALETTE.get(label, "#999999") # Default grey
