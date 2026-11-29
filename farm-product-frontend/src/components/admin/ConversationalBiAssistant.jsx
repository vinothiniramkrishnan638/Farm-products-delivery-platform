import { useState, useEffect } from "react";
import { queryBusinessIntelligence, getBiSuggestions } from "../../api/aiApi";

/**
 * Conversational Business Intelligence Assistant Component
 * Allows administrators to ask natural language analytical questions,
 * inspect AI-generated SQL query insights, and interact with chart breakdowns.
 */
const ConversationalBiAssistant = () => {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [suggestions, setSuggestions] = useState([]);

  useEffect(() => {
    loadSuggestions();
    handleSearch("Show me revenue by category and sales share");
  }, []);

  const loadSuggestions = async () => {
    try {
      const res = await getBiSuggestions();
      setSuggestions(res.data.suggestions || []);
    } catch (err) {
      // Fallback local prompts
      setSuggestions([
        { label: "📊 Category Revenue", query: "Show me revenue by category and sales share" },
        { label: "🏆 Top Selling Products", query: "Which products are selling the most units?" },
        { label: "📦 Order Fulfillment", query: "What is the order status funnel?" },
        { label: "💎 Top Customers", query: "Who are our highest spend customers?" }
      ]);
    }
  };

  const handleSearch = async (promptText) => {
    const q = promptText || query;
    if (!q.trim()) return;

    try {
      setLoading(true);
      setError("");
      const res = await queryBusinessIntelligence(q);
      setResult(res.data);
      setQuery(q);
    } catch (err) {
      setError("Failed to execute analytical query. Please check admin permissions.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-3xl border border-emerald-100 shadow-sm p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-gray-100 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xl">💡</span>
            <h2 className="text-base font-extrabold text-gray-900 font-heading">
              AI Conversational Business Intelligence
            </h2>
            <span className="text-[10px] bg-emerald-600 text-white font-bold px-2 py-0.5 rounded-full uppercase tracking-wider">
              Text-to-Insights
            </span>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Ask any questions in plain English regarding sales, inventory velocity, orders, and customer cohorts
          </p>
        </div>

        <span className="text-[11px] bg-slate-100 text-slate-700 font-semibold px-3 py-1 rounded-xl self-start sm:self-auto">
          🛡️ Grounded Read-Only SQL Engine
        </span>
      </div>

      {/* Natural Language Query Bar */}
      <div className="space-y-3">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSearch();
          }}
          className="flex items-center gap-2"
        >
          <div className="relative flex-1">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask anything... (e.g. 'What is our best selling category?', 'Who are top customers?')"
              className="w-full text-xs sm:text-sm pl-4 pr-10 py-3 bg-gray-50 border border-gray-200 rounded-2xl focus:outline-none focus:border-emerald-500 focus:bg-white transition text-gray-800"
            />
            {query && (
              <button
                type="button"
                onClick={() => setQuery("")}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 text-xs cursor-pointer"
              >
                ✕
              </button>
            )}
          </div>

          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="px-5 py-3 bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs sm:text-sm font-bold rounded-2xl transition flex items-center gap-2 cursor-pointer shadow-xs flex-shrink-0"
          >
            <span>{loading ? "Analyzing..." : "Ask AI"}</span>
            <span>✨</span>
          </button>
        </form>

        {/* Preset Prompt Suggestion Chips */}
        <div className="flex items-center gap-1.5 flex-wrap">
          <span className="text-[11px] text-gray-400 font-semibold mr-1">Suggested:</span>
          {suggestions.map((item, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => handleSearch(item.query)}
              className="text-[11px] bg-emerald-50 hover:bg-emerald-100 text-emerald-800 font-semibold px-2.5 py-1 rounded-xl border border-emerald-200/60 transition cursor-pointer"
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      {/* Error state */}
      {error && (
        <div className="bg-red-50 text-red-700 text-xs font-semibold p-3 rounded-xl border border-red-200">
          ⚠️ {error}
        </div>
      )}

      {/* Results View */}
      {result && (
        <div className="space-y-6 animate-in fade-in duration-200">
          {/* Executive Summary Card */}
          <div className="bg-gradient-to-r from-emerald-50 via-green-50 to-teal-50 rounded-2xl p-4 border border-emerald-200/80">
            <div className="flex items-start gap-3">
              <span className="text-xl">🤖</span>
              <div className="space-y-1 text-xs text-gray-800 leading-relaxed font-medium">
                <p>{result.summary.replace(/\*\*/g, "")}</p>
              </div>
            </div>
          </div>

          {/* Key Metrics Ribbon */}
          {result.key_metrics && result.key_metrics.length > 0 && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {result.key_metrics.map((km, idx) => (
                <div key={idx} className="bg-gray-50/80 rounded-2xl p-3 border border-gray-100 text-center">
                  <p className="text-[10px] font-bold text-gray-500 uppercase tracking-wider">{km.label}</p>
                  <p className="text-base sm:text-lg font-black text-gray-900 mt-0.5">{km.value}</p>
                </div>
              ))}
            </div>
          )}

          {/* Graphical Data Visualization (Horizontal Bar Visualizer) */}
          {result.chart_data?.labels?.length > 0 && (
            <div className="bg-white rounded-2xl border border-gray-100 p-4 space-y-3">
              <div className="flex items-center justify-between text-xs pb-2 border-b border-gray-100">
                <span className="font-bold text-gray-800 flex items-center gap-1.5">
                  <span>📈</span> Visual Breakdown Comparison
                </span>
                <span className="text-[11px] text-gray-400">Values sorted by revenue / volume</span>
              </div>

              {/* Responsive SVG / CSS Bar Chart */}
              <div className="space-y-2.5 pt-1">
                {result.chart_data.labels.map((label, idx) => {
                  const val = result.chart_data.datasets[0]?.data[idx] || 0;
                  const maxVal = Math.max(...result.chart_data.datasets[0].data, 1);
                  const percentage = Math.round((val / maxVal) * 100);

                  return (
                    <div key={idx} className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-bold text-gray-700">{label}</span>
                        <span className="font-extrabold text-emerald-800">
                          {typeof val === "number" && val > 100 ? `₹${val.toLocaleString()}` : `${val} units`}
                        </span>
                      </div>
                      <div className="w-full h-3 bg-gray-100 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-emerald-500 to-green-600 rounded-full transition-all duration-500"
                          style={{ width: `${Math.max(percentage, 5)}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Granular SQL Data Table */}
          {result.table_data?.length > 0 && (
            <div className="border border-gray-100 rounded-2xl overflow-hidden">
              <div className="px-4 py-3 bg-gray-50/80 border-b border-gray-100 flex items-center justify-between">
                <h4 className="text-xs font-bold text-gray-700 uppercase tracking-wider">
                  Aggregated Query Records
                </h4>
                <span className="text-[11px] text-gray-400 font-medium">
                  {result.table_data.length} records retrieved
                </span>
              </div>
              <div className="overflow-x-auto no-scrollbar">
                <table className="w-full text-left text-xs">
                  <thead className="bg-gray-50/50 text-gray-500 border-b border-gray-100 font-semibold">
                    <tr>
                      {result.table_columns.map((col, idx) => (
                        <th key={idx} className="py-2.5 px-3">{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100 text-gray-700">
                    {result.table_data.map((row, idx) => (
                      <tr key={idx} className="hover:bg-gray-50/50 transition">
                        {Object.values(row).map((val, cIdx) => (
                          <td key={cIdx} className="py-2.5 px-3 font-medium">
                            {typeof val === "number" && val > 1000 ? `₹${val.toLocaleString()}` : String(val)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default ConversationalBiAssistant;
