import { useState, useEffect } from "react";
import Loader from "../../components/Loader";
import { Link } from "react-router-dom";
import SummaryCard from "../../components/admin/SummaryCard";
import ConversationalBiAssistant from "../../components/admin/ConversationalBiAssistant";
import { getDashboardSummary } from "../../api/adminApi";

const AdminDashboardHome = () => {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadSummary();
  }, []);

  const loadSummary = async () => {
    try {
      setLoading(true);
      setError("");
      const res = await getDashboardSummary();
      setSummary(res.data);
    } catch (err) {
      setError("Failed to load dashboard summary. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <Loader text="Loading dashboard..." />;
  if (error) return <div className="bg-red-100 text-red-700 text-sm font-semibold border border-red-200 rounded-lg px-4 py-3">{error}</div>;

  return (
    <div>
      <p className="text-xl font-extrabold text-gray-800 font-heading mb-5">Dashboard Overview</p>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <SummaryCard label="Total Customers" value={summary.total_customers} />
        <SummaryCard label="Total Categories" value={summary.total_categories} />
        <SummaryCard label="Total Products" value={summary.total_products} />
        <SummaryCard label="Total Orders" value={summary.total_orders} />
        <SummaryCard label="Pending Orders" value={summary.pending_orders} color="text-yellow-600" />
        <SummaryCard label="Delivered Orders" value={summary.delivered_orders} color="text-green-600" />
        <SummaryCard label="Total Revenue" value={`₹${summary.total_revenue}`} color="text-green-700" />
      </div>

      {/* AI Demand Forecasting Banner */}
      <div className="mt-8 bg-gradient-to-r from-emerald-900 via-emerald-800 to-green-900 text-white rounded-3xl p-6 shadow-md flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border border-emerald-700/50">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xl">📈</span>
            <h3 className="text-base font-extrabold tracking-tight">AI Predictive Demand Forecasting</h3>
            <span className="text-[10px] bg-emerald-500/30 text-emerald-200 border border-emerald-400/30 font-bold px-2 py-0.5 rounded-full uppercase">
              Live Forecaster
            </span>
          </div>
          <p className="text-xs text-emerald-200/90 mt-1 max-w-xl">
            Machine Learning regression analysis is projecting upcoming weekly sales trends, weekend meat/dairy volume surges, and proactive inventory replenishment targets.
          </p>
        </div>

        <Link
          to="/admin/dashboard/reports"
          className="whitespace-nowrap px-4 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-gray-950 font-bold text-xs shadow-md transition-all duration-200 flex items-center gap-1.5 cursor-pointer"
        >
          <span>View Forecast Reports</span>
          <span>➔</span>
        </Link>
      </div>

      {/* AI Business Intelligence & Conversational Analytics Assistant */}
      <div className="mt-8">
        <ConversationalBiAssistant />
      </div>
    </div>
  );
};

export default AdminDashboardHome;