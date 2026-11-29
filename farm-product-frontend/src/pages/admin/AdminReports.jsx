import { useState, useEffect } from "react";
import Loader from "../../components/Loader";
import SummaryCard from "../../components/admin/SummaryCard";
import ForecastTrendChart from "../../components/forecasting/ForecastTrendChart";
import StockoutAlertPanel from "../../components/forecasting/StockoutAlertPanel";
import InventoryHealthPanel from "../../components/inventory/InventoryHealthPanel";
import { getForecastOverview, seedOrderHistory } from "../../api/aiApi";

const AdminReports = () => {
  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(true);
  const [seeding, setSeeding] = useState(false);
  const [seedSuccess, setSeedSuccess] = useState("");
  const [error, setError] = useState("");
  const [filterTerm, setFilterTerm] = useState("");

  useEffect(() => {
    loadForecast();
  }, []);

  const loadForecast = async () => {
    try {
      setLoading(true);
      setError("");
      const res = await getForecastOverview();
      setForecast(res.data);
    } catch (err) {
      setError("Failed to load demand forecasting reports. Please check backend connection.");
    } finally {
      setLoading(false);
    }
  };

  const handleSeedHistory = async () => {
    try {
      setSeeding(true);
      setSeedSuccess("");
      const res = await seedOrderHistory(35);
      setSeedSuccess(res.data.message || "Historical training data synced successfully!");
      await loadForecast();
      setTimeout(() => setSeedSuccess(""), 4000);
    } catch (err) {
      setError("Failed to seed transaction history.");
    } finally {
      setSeeding(false);
    }
  };

  if (loading) return <Loader text="Loading AI predictive reports & demand forecasts..." />;
  if (error) return <div className="bg-red-100 text-red-700 text-sm font-semibold border border-red-200 rounded-lg px-4 py-3">{error}</div>;

  const filteredProducts = (forecast?.top_demand_products || []).filter((p) =>
    p.product_name.toLowerCase().includes(filterTerm.toLowerCase()) ||
    p.category_name.toLowerCase().includes(filterTerm.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Header & Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-2 border-b border-gray-200">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-extrabold text-gray-800 font-heading">
              AI Demand Forecasting & Sales Intelligence
            </h1>
            <span className="text-[10px] bg-emerald-600 text-white font-bold px-2 py-0.5 rounded-full uppercase tracking-wider">
              ML Forecaster
            </span>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Predictive sales curves, seasonality weighting, and proactive inventory replenishment planning
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleSeedHistory}
            disabled={seeding}
            className="text-xs bg-emerald-50 hover:bg-emerald-100 text-emerald-800 font-semibold px-3 py-2 rounded-xl border border-emerald-200 transition-all flex items-center gap-1.5 cursor-pointer disabled:opacity-50"
            title="Populate 30-day realistic transactions for ML model training"
          >
            <span>⚡</span>
            <span>{seeding ? "Training & Seeding..." : "Sync Historical Data"}</span>
          </button>
        </div>
      </div>

      {seedSuccess && (
        <div className="bg-emerald-100 text-emerald-800 text-xs font-bold border border-emerald-300 rounded-xl px-4 py-2.5 animate-in fade-in duration-200">
          ✅ {seedSuccess}
        </div>
      )}

      {/* Top Predictive Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <SummaryCard
          label="7-Day Predicted Revenue"
          value={`₹${forecast.total_predicted_revenue.toLocaleString()}`}
          color="text-emerald-700"
        />
        <SummaryCard
          label="7-Day Predicted Volume"
          value={`${forecast.total_predicted_units} Units`}
          color="text-green-600"
        />
        <SummaryCard
          label="Model Confidence Level"
          value={forecast.model_confidence}
          color="text-emerald-800"
        />
        <SummaryCard
          label="Stockout Warnings"
          value={`${forecast.critical_stockout_alerts.length} Items`}
          color={forecast.critical_stockout_alerts.length > 0 ? "text-amber-600" : "text-green-600"}
        />
      </div>

      {/* Charts & Warning Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ForecastTrendChart data={forecast.daily_trend} />
        </div>
        <div className="lg:col-span-1">
          <StockoutAlertPanel alerts={forecast.critical_stockout_alerts} />
        </div>
      </div>

      {/* AI Smart Inventory & Food Waste Prevention Health Panel */}
      <InventoryHealthPanel />

      {/* Product-Level Demand Ranking Table */}
      <div className="bg-white rounded-2xl border border-gray-200/80 p-5 shadow-xs">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
          <div>
            <h3 className="text-sm font-bold text-gray-800 flex items-center gap-1.5">
              <span>📊</span> Product-Wise 7-Day Demand Breakdown
            </h3>
            <p className="text-xs text-gray-400">
              Ranked by predicted unit demand for proactive harvesting & inventory prep
            </p>
          </div>

          <input
            type="text"
            value={filterTerm}
            onChange={(e) => setFilterTerm(e.target.value)}
            placeholder="Filter product or category..."
            className="text-xs px-3 py-1.5 bg-gray-50 border border-gray-200 rounded-xl focus:outline-none focus:border-emerald-500 w-full sm:w-64 text-gray-700"
          />
        </div>

        <div className="overflow-x-auto no-scrollbar">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-gray-50/80 text-gray-500 font-semibold border-b border-gray-100">
                <th className="py-2.5 px-3">Product</th>
                <th className="py-2.5 px-3">Category</th>
                <th className="py-2.5 px-3">Current Stock</th>
                <th className="py-2.5 px-3">Predicted 7D Units</th>
                <th className="py-2.5 px-3">Predicted 7D Revenue</th>
                <th className="py-2.5 px-3">Inventory Status</th>
                <th className="py-2.5 px-3">Recommended Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 text-gray-700">
              {filteredProducts.map((p) => (
                <tr key={p.product_id} className="hover:bg-gray-50/50 transition">
                  <td className="py-3 px-3 font-bold text-gray-900">{p.product_name}</td>
                  <td className="py-3 px-3 text-gray-500">{p.category_name}</td>
                  <td className="py-3 px-3 font-semibold">{p.current_stock} {p.unit}</td>
                  <td className="py-3 px-3 font-extrabold text-emerald-700">{p.predicted_7d_units} {p.unit}</td>
                  <td className="py-3 px-3 font-bold">₹{p.predicted_7d_revenue.toLocaleString()}</td>
                  <td className="py-3 px-3">
                    {p.stockout_risk ? (
                      <span className="text-[10px] font-bold bg-amber-100 text-amber-800 px-2 py-0.5 rounded-full border border-amber-200">
                        ⚠️ Stockout Risk
                      </span>
                    ) : (
                      <span className="text-[10px] font-bold bg-green-100 text-green-800 px-2 py-0.5 rounded-full">
                        ✓ Optimal Stock
                      </span>
                    )}
                  </td>
                  <td className="py-3 px-3">
                    {p.stockout_risk ? (
                      <span className="text-amber-800 font-bold text-[11px]">
                        Restock +{p.suggested_restock_units} {p.unit}
                      </span>
                    ) : (
                      <span className="text-gray-400 text-[11px]">No action required</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default AdminReports;
