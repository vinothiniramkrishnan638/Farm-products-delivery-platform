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
