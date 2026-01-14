# How to Run the Microprotein Dashboard

This guide explains how to launch both the Backend (FastAPI) and Frontend (React) servers.

## Prerequisites

- **Python 3.9+** (for the backend)
- **Node.js 16+** & **npm** (for the frontend)

## 1. Start the Backend (API)

The backend handles data processing and analysis.

1.  Open a terminal and navigate to the `backend` directory:
    ```bash
    cd backend
    ```

2.  Activate your virtual environment (if you haven't created one, create it first):
    ```bash
    # Create (one time only)
    python3 -m venv ../.venv
    
    # Activate
    source ../.venv/bin/activate
    ```

3.  Install dependencies (if not already installed):
    ```bash
    pip install -r ../requirements.txt
    ```

4.  Start the FastAPI server:
    ```bash
    uvicorn main:app --reload --port 8000
    ```
    
    *You should see "Application startup complete" and "Successfully loaded default datasets".*

## 2. Start the Frontend (UI)

The frontend visualizes the data in your browser.

1.  Open a **new** terminal window/tab.

2.  Navigate to the `frontend` directory:
    ```bash
    cd frontend
    ```

3.  Install dependencies (one time only):
    ```bash
    npm install
    ```

4.  Start the development server:
    ```bash
    npm run dev
    ```

5.  Open the link shown in the terminal (usually `http://localhost:5173`) in your web browser.

## Using the Dashboard

1.  **Default Data**: The application automatically loads the 4 CSV files found in the project root (`Canonical_Standard.csv`, etc.).
2.  **Toggle Datasets**: Use the sidebar toggle to switch between **Canonical** and **iORFs**.
3.  **Explore Tabs**:
    - **Sensitivity**: Compare models and view Flow Diagrams (Sankey).
    - **Rescue**: View "No-Met" analysis and Rescue matrix.
    - **Length**: Analyze instability and performance across different protein sizes.
