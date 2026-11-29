import api from "./axios";

export const sendChatMessage = async (message, conversationId = null, language = "auto") => {
    return await api.post("/ai/chat", {
        message,
        conversation_id: conversationId,
        language,
    });
};

export const getChatHistory = async (conversationId) => {
    return await api.get(`/ai/chat/history?conversation_id=${encodeURIComponent(conversationId)}`);
};

export const clearChatHistory = async (conversationId) => {
    return await api.post(`/ai/chat/clear?conversation_id=${encodeURIComponent(conversationId)}`);
};

export const getChatSuggestions = async (language = "auto") => {
    return await api.get(`/ai/chat/suggestions?language=${encodeURIComponent(language)}`);
};

// AI Recommendation APIs
export const getPersonalizedRecommendations = async (limit = 6) => {
    return await api.get(`/ai/recommendations/personalized?limit=${limit}`);
};

export const getFrequentlyBoughtTogether = async (productId, limit = 4) => {
    return await api.get(`/ai/recommendations/frequently-bought-together/${productId}?limit=${limit}`);
};

export const getSimilarProducts = async (productId, limit = 4) => {
    return await api.get(`/ai/recommendations/similar/${productId}?limit=${limit}`);
};

// AI Demand Forecasting APIs
export const getForecastOverview = async () => {
    return await api.get("/ai/forecasting/overview");
};

export const getDailyDemandForecast = async (days = 7) => {
    return await api.get(`/ai/forecasting/daily?days=${days}`);
};

export const getProductDemandRanking = async () => {
    return await api.get("/ai/forecasting/products");
};

export const seedOrderHistory = async (targetCount = 35) => {
    return await api.post(`/ai/forecasting/seed-history?target_count=${targetCount}`);
};

// AI Smart Inventory & Food Waste Prevention APIs
export const getInventoryOverview = async () => {
    return await api.get("/ai/inventory/overview");
};

export const getPerishabilityAnalysis = async () => {
    return await api.get("/ai/inventory/perishability");
};

export const getDiscountRecommendations = async () => {
    return await api.get("/ai/inventory/discounts");
};

export const getFarmRescueDeals = async () => {
    return await api.get("/ai/inventory/rescue-deals");
};

// Phase 6: AI Delivery Route Optimization APIs
export const getOptimizedDeliveryRoute = async () => {
    return await api.get("/ai/delivery/route-optimization");
};

export const getDeliveryHubInfo = async () => {
    return await api.get("/ai/delivery/hub-info");
};

// Phase 7: AI Business Intelligence & Conversational Analytics APIs
export const queryBusinessIntelligence = async (queryText) => {
    return await api.post("/ai/bi/query", { query: queryText });
};

export const getBiSuggestions = async () => {
    return await api.get("/ai/bi/suggestions");
};





