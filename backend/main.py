from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
import os
from typing import List
from analysis import manager

app = FastAPI(title="Microprotein Dashboard API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Microprotein Dashboard API is running"}

@app.on_event("startup")
async def startup_event():
    # Try to load default CSVs from parent directory
    defaults = {
        'Canonical_Standard': '../Canonical_Standard.csv',
        'Canonical_Robust': '../Canonical_Robust.csv',
        'iORFs_Standard': '../iORFs_Standard.csv',
        'iORFs_Robust': '../iORFs_Robust.csv'
    }
    
    loaded_files = {}
    try:
        for key, path in defaults.items():
            if os.path.exists(path):
                loaded_files[key] = pd.read_csv(path)
            else:
                print(f"Warning: Default file {path} not found.")
                
        if len(loaded_files) == 4:
            manager.load_data(loaded_files)
            print("Successfully loaded default datasets.")
    except Exception as e:
        print(f"Error loading defaults: {e}")

@app.get("/api/upload-status")
def get_upload_status():
    if manager.data:
        return {"loaded": True, "counts": {k: len(v) for k, v in manager.data.items()}}
    return {"loaded": False}

@app.post("/api/load-data")
async def load_data(
    canonical_standard: UploadFile = File(...),
    canonical_robust: UploadFile = File(...),
    iorfs_standard: UploadFile = File(...),
    iorfs_robust: UploadFile = File(...)
):
    try:
        files = {}
        files['Canonical_Standard'] = pd.read_csv(io.StringIO(str(await canonical_standard.read(), 'utf-8')))
        files['Canonical_Robust'] = pd.read_csv(io.StringIO(str(await canonical_robust.read(), 'utf-8')))
        files['iORFs_Standard'] = pd.read_csv(io.StringIO(str(await iorfs_standard.read(), 'utf-8')))
        files['iORFs_Robust'] = pd.read_csv(io.StringIO(str(await iorfs_robust.read(), 'utf-8')))
        
        manager.load_data(files)
        return {"message": "Data loaded successfully", "counts": {k: len(v) for k, v in files.items()}}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/sensitivity-stats")
async def get_sensitivity_stats(dataset_type: str):
    if dataset_type not in ["Canonical", "iORFs"]: raise HTTPException(status_code=400)
    result = manager.get_sensitivity_stats(dataset_type)
    if "error" in result: raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.get("/api/rescue-matrix")
async def get_rescue_matrix(dataset_type: str):
    if dataset_type not in ["Canonical", "iORFs"]: raise HTTPException(status_code=400)
    result = manager.get_rescue_analytics(dataset_type)
    if "error" in result: raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.get("/api/length-analysis")
async def get_length_analysis(dataset_type: str):
    # Old endpoint for compatibility, or redirect?
    # Let's keep it but maybe it returns the simple one.
    # The frontend uses this.
    # We should probably update the frontend to use the DETAILED one.
    if dataset_type not in ["Canonical", "iORFs"]: raise HTTPException(status_code=400)
    #manager.get_length_analysis(dataset_type) # This method was overwritten in analysis.py? 
    # Ah, I replaced DataManager class. I removed get_length_analysis legacy method.
    # I should re-add it or have the new engine handle it.
    # For now, let's use the new detailed engine and return a subset or just return it and let frontend adapt.
    result = manager.get_length_analysis_detailed(dataset_type)
    if "error" in result: raise HTTPException(status_code=400, detail=result["error"])
    return result

# --- NEW ENDPOINTS ---

@app.get("/api/flow-analysis")
async def get_flow_analysis(dataset_type: str):
    if dataset_type not in ["Canonical", "iORFs"]: raise HTTPException(status_code=400)
    result = manager.get_flow_analysis(dataset_type)
    if "error" in result: raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.get("/api/detailed-length-analysis")
async def get_detailed_length_analysis(dataset_type: str):
    if dataset_type not in ["Canonical", "iORFs"]: raise HTTPException(status_code=400)
    result = manager.get_length_analysis_detailed(dataset_type)
    if "error" in result: raise HTTPException(status_code=400, detail=result["error"])
    return result
