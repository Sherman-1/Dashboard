import axios from 'axios';

// Use environment variable for production, fallback to localhost for development
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const api = {
    loadData: async (formData) => {
        const response = await axios.post(`${API_URL}/load-data`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    },

    checkStatus: async () => {
        try {
            const response = await axios.get(`${API_URL}/upload-status`);
            return response.data;
        } catch (error) {
            return { loaded: false };
        }
    },

    getSensitivityStats: async (datasetType) => {
        const response = await axios.get(`${API_URL}/sensitivity-stats`, {
            params: { dataset_type: datasetType }
        });
        return response.data;
    },

    getRescueMatrix: async (datasetType) => {
        const response = await axios.get(`${API_URL}/rescue-matrix`, {
            params: { dataset_type: datasetType }
        });
        return response.data;
    },

    getLengthAnalysis: async (datasetType) => {
        // Use detailed endpoint now
        const response = await axios.get(`${API_URL}/detailed-length-analysis`, {
            params: { dataset_type: datasetType }
        });
        return response.data;
    },

    getFlowAnalysis: async (datasetType) => {
        const response = await axios.get(`${API_URL}/flow-analysis`, {
            params: { dataset_type: datasetType }
        });
        return response.data;
    }
};
