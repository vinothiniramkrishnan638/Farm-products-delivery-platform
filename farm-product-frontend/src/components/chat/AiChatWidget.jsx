import { useState, useEffect, useRef } from "react";
import { sendChatMessage, getChatSuggestions, clearChatHistory } from "../../api/aiApi";

const AiChatWidget = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [language, setLanguage] = useState("auto"); // "auto", "en", "ta"
  const [inputMessage, setInputMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const [conversationId, setConversationId] = useState(() => {
    return sessionStorage.getItem("vf_ai_conv_id") || "conv_" + Math.random().toString(36).substring(2, 9);
  });

  const [messages, setMessages] = useState([
    {
      id: "welcome",
      sender: "bot",
      text: "🌾 **Welcome to Village Fresh AI Assistant!**\n\nI can help you explore fresh organic products, check real-time stock & prices, or track your orders in English and தமிழ்.\n\nHow can I help you today?",
      suggestedActions: ["🥛 Fresh Cow Milk", "🍗 Country Chicken", "📦 Track My Order", "பசும்பால் விலை என்ன?"]
    }
  ]);

  const messagesEndRef = useRef(null);

  useEffect(() => {
    sessionStorage.setItem("vf_ai_conv_id", conversationId);
  }, [conversationId]);

  useEffect(() => {
    if (isOpen) {
      loadSuggestions(language);
    }
  }, [isOpen, language]);

  useEffect(() => {
    if (isOpen) {
      scrollToBottom();
    }
  }, [messages, isOpen]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const loadSuggestions = async (lang) => {
    try {
      const res = await getChatSuggestions(lang);
      if (res.data?.suggestions) {
        setSuggestions(res.data.suggestions);
      }
    } catch (e) {
      // Fallback local suggestions
      if (lang === "ta") {
        setSuggestions([
          { label: "🥛 பசும்பால் இருப்பு", query: "பசும்பால் தற்போது இருப்பு உள்ளதா?" },
          { label: "🍗 நாட்டுக்கோழி விலை", query: "நாட்டுக்கோழி விலை என்ன?" },
          { label: "📦 எனது ஆர்டர்", query: "எனது ஆர்டரின் நிலை என்ன?" }
        ]);
      } else {
        setSuggestions([
          { label: "🥛 Fresh Cow Milk", query: "Is fresh cow milk currently in stock?" },
          { label: "🍗 Country Chicken Rate", query: "What is the price of country chicken?" },
          { label: "📦 Track My Order", query: "Where is my latest order?" }
        ]);
      }
    }
  };

  const handleSendMessage = async (textToSend) => {
    const query = (textToSend || inputMessage).trim();
    if (!query || loading) return;

    const userMsg = {
      id: "u_" + Date.now(),
      sender: "user",
      text: query
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputMessage("");
    setLoading(true);

    try {
      const res = await sendChatMessage(query, conversationId, language);
      const data = res.data;

      const botMsg = {
        id: "b_" + Date.now(),
        sender: "bot",
        text: data.response,
        intent: data.intent,
        suggestedActions: data.suggested_actions || []
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      const errorMsg = {
        id: "err_" + Date.now(),
        sender: "bot",
        text: language === "ta" 
          ? "மன்னிக்கவும், சேவையகத்துடன் தொடர்பு கொள்வதில் பிழை ஏற்பட்டது. சிறிது நேரம் கழித்து மீண்டும் முயற்சிக்கவும்."
          : "Sorry, I encountered an issue connecting to the farm server. Please verify the backend is running and try again."
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleClearChat = async () => {
    try {
      await clearChatHistory(conversationId);
    } catch (e) {
      // ignore
    }
    const newId = "conv_" + Math.random().toString(36).substring(2, 9);
    setConversationId(newId);
    setMessages([
      {
        id: "cleared_welcome",
        sender: "bot",
        text: language === "ta"
          ? "உரையாடல் அழிக்கப்பட்டது. புதிய பண்ணைப் பொருட்களைப் பற்றி என்ன அறிய விரும்புகிறீர்கள்?"
          : "Conversation refreshed! What farm fresh items would you like to explore today?",
        suggestedActions: language === "ta" 
          ? ["பசும்பால் இருப்பு", "நாட்டுக்கோழி", "ஆர்டர் நிலை"] 
          : ["Fresh Cow Milk", "Country Chicken", "Track Order"]
      }
    ]);
  };

  const toggleLanguage = () => {
    const nextLang = language === "en" ? "ta" : (language === "ta" ? "auto" : "en");
    setLanguage(nextLang);
  };

  return (
    <aside aria-label="Village Fresh AI Assistant" className="fixed bottom-6 right-6 z-50 font-sans">
      {/* Floating Action Button */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="flex items-center gap-2.5 bg-gradient-to-r from-emerald-600 to-green-700 text-white px-5 py-3.5 rounded-full shadow-2xl hover:scale-105 active:scale-95 transition-all duration-200 border-2 border-emerald-400/40 group cursor-pointer"
        >
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-200 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-300"></span>
          </span>
          <svg className="w-5 h-5 text-white animate-pulse" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
          </svg>
          <span className="font-semibold text-sm tracking-wide">AI Farm Assistant</span>
        </button>
      )}

      {/* Chat Window Modal */}
      {isOpen && (
        <div className="bg-white rounded-2xl shadow-2xl w-[92vw] sm:w-[420px] h-[580px] max-h-[85vh] flex flex-col border border-emerald-100 overflow-hidden animate-in fade-in zoom-in-95 duration-200">
          {/* Header */}
          <div className="bg-gradient-to-r from-emerald-700 via-emerald-600 to-green-600 text-white px-4 py-3.5 flex items-center justify-between shadow-md">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-full bg-white/20 backdrop-blur-sm flex items-center justify-center font-bold text-lg text-emerald-100 border border-white/30">
                🌱
              </div>
              <div>
                <h3 className="font-bold text-sm tracking-wide leading-tight flex items-center gap-1.5">
                  Village Fresh AI
                  <span className="text-[10px] bg-emerald-900/60 text-emerald-200 px-1.5 py-0.5 rounded-full font-mono uppercase">
                    v2.0
                  </span>
                </h3>
                <p className="text-[11px] text-emerald-100/90 flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-300 animate-pulse"></span>
                  Grounded with Live Database
                </p>
              </div>
            </div>

            <div className="flex items-center gap-1.5">
              {/* Language Switcher Pill */}
              <button
                onClick={toggleLanguage}
                title="Switch Language (Auto / English / தமிழ்)"
                className="text-xs bg-white/15 hover:bg-white/25 text-white px-2.5 py-1 rounded-full font-semibold border border-white/20 transition-all cursor-pointer"
              >
                {language === "auto" ? "🌐 Auto" : (language === "ta" ? "🇮🇳 தமிழ்" : "🇬🇧 English")}
              </button>

              {/* Clear Chat */}
              <button
                onClick={handleClearChat}
                title="Clear Conversation"
                className="p-1.5 hover:bg-white/20 rounded-lg text-emerald-100 hover:text-white transition cursor-pointer"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>

              {/* Close Button */}
              <button
                onClick={() => setIsOpen(false)}
                className="p-1.5 hover:bg-white/20 rounded-lg text-emerald-100 hover:text-white transition cursor-pointer"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          {/* Messages Container */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3.5 bg-gray-50/60 scroll-smooth">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`flex flex-col ${m.sender === "user" ? "items-end" : "items-start"}`}
              >
                <div
                  className={`max-w-[85%] px-3.5 py-2.5 rounded-2xl text-[13px] leading-relaxed shadow-sm whitespace-pre-line ${
                    m.sender === "user"
                      ? "bg-emerald-600 text-white rounded-br-none"
                      : "bg-white text-gray-800 border border-gray-200/80 rounded-bl-none font-normal"
                  }`}
                >
                  {m.text}
                </div>

                {/* Suggested Action Chips from Bot */}
                {m.suggestedActions && m.suggestedActions.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mt-2 max-w-[88%]">
                    {m.suggestedActions.map((action, i) => (
                      <button
                        key={i}
                        onClick={() => handleSendMessage(action)}
                        className="text-[11px] bg-emerald-50 hover:bg-emerald-100 text-emerald-800 font-medium px-2.5 py-1 rounded-full border border-emerald-200 transition-colors shadow-2xs cursor-pointer"
                      >
                        {action}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))}

            {/* Typing Indicator */}
            {loading && (
              <div className="flex items-center gap-1.5 bg-white border border-gray-200 px-3.5 py-2.5 rounded-2xl rounded-bl-none w-fit shadow-xs">
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-bounce"></span>
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-bounce [animation-delay:0.2s]"></span>
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-bounce [animation-delay:0.4s]"></span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Quick Suggestions Ribbon */}
          {suggestions.length > 0 && (
            <div className="px-3 py-1.5 bg-white border-t border-gray-100 flex items-center gap-1.5 overflow-x-auto no-scrollbar">
              <span className="text-[10px] text-gray-400 font-semibold uppercase tracking-wider shrink-0">
                Quick:
              </span>
              {suggestions.map((s, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSendMessage(s.query)}
                  className="text-[11px] bg-gray-100 hover:bg-emerald-50 hover:text-emerald-700 text-gray-700 px-2.5 py-0.5 rounded-full whitespace-nowrap transition-colors cursor-pointer shrink-0"
                >
                  {s.label}
                </button>
              ))}
            </div>
          )}

          {/* Input Form */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
            className="p-3 bg-white border-t border-gray-200/80 flex items-center gap-2"
          >
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder={
                language === "ta" 
                  ? "கேள்வியைத் தட்டச்சு செய்யவும்... (எ.கா. பசும்பால் விலை?)" 
                  : "Ask about fresh milk, eggs, order status..."
              }
              className="flex-1 text-xs sm:text-sm px-3.5 py-2.5 bg-gray-100/80 hover:bg-gray-100 focus:bg-white rounded-xl border border-transparent focus:border-emerald-500 focus:outline-none transition-all placeholder:text-gray-400 text-gray-800"
            />
            <button
              type="submit"
              disabled={!inputMessage.trim() || loading}
              className="bg-emerald-600 hover:bg-emerald-700 disabled:bg-gray-300 text-white p-2.5 rounded-xl transition shadow-xs cursor-pointer disabled:cursor-not-allowed"
              title="Send"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            </button>
          </form>
        </div>
      )}
    </aside>
  );
};

export default AiChatWidget;
