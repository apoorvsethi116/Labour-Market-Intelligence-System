import axios from "axios";

// Set VITE_API_BASE_URL in frontend/.env for deployments.
// Local development continues to use the FastAPI server by default.
const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api",
  timeout: 15000,
});

export const getHealth = () => api.get("/health");
export const getOverview = () => api.get("/dashboard/overview");
export const getFilters = () => api.get("/filters");
export const getForecasts = (params = {}) =>
  api.get("/forecasts", { params });
export const getCityAnalytics = () => api.get("/analytics/cities");
export const getSectorAnalytics = () => api.get("/analytics/sectors");
export const getSkillDemand = (groupBy = "overall") =>
  api.get("/skills/demand", { params: { group_by: groupBy } });
export const getSkillGaps = (params = {}) =>
  api.get("/skill-gaps", { params });
export const getRecommendations = (params = {}) =>
  api.get("/recommendations", { params });

export default api;
