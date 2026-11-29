import { useState, useEffect } from "react";
import { getInventoryOverview } from "../../api/aiApi";

const InventoryHealthPanel = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await getInventoryOverview();
      setData(res.data);
    } catch (e) {
      setData(null);
    } finally {
      setLoading(false);
    }
  };

  if (loading || !data) return null;

  return (
    <div className="bg-white rounded-2xl border border-gray-200/80 p-5 shadow-xs">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xl">🥗</span>
            <h3 className="text-sm font-bold text-gray-800">
              Smart Inventory & Food Waste Prevention
            </h3>
            <span className="text-[10px] bg-emerald-100 text-emerald-800 font-bold px-2 py-0.5 rounded-full uppercase">
              Perishability AI
            </span>
          </div>
          <p className="text-xs text-gray-400 mt-0.5">
            Days of Supply (DoS) monitoring against perishable shelf life with dynamic markdown recommendations
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="text-right">
            <span className="text-[10px] text-gray-400 uppercase font-semibold block">Potential Loss Risk</span>
            <span className="text-xs font-black text-red-600">₹{data.total_potential_loss_value.toLocaleString()}</span>
          </div>
          <div className="text-right pl-3 border-l border-gray-100">
            <span className="text-[10px] text-gray-400 uppercase font-semibold block">Salvageable Value</span>
            <span className="text-xs font-black text-emerald-700">₹{data.estimated_salvageable_revenue.toLocaleString()}</span>
          </div>
        </div>
      </div>

      {/* Discount Markdown Recommendations Table */}
      <div className="overflow-x-auto no-scrollbar mt-3">
        <table className="w-full text-left text-xs border-collapse">
          <thead>
            <tr className="bg-gray-50/80 text-gray-500 font-semibold border-b border-gray-100">
              <th className="py-2 px-3">Product</th>
              <th className="py-2 px-3">Warehouse Stock</th>
              <th className="py-2 px-3">Current Price</th>
              <th className="py-2 px-3">Recommended Markdown</th>
              <th className="py-2 px-3">Promo Price</th>
              <th className="py-2 px-3">Expected Turnover Lift</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100 text-gray-700">
            {data.discount_recommendations.map((rec) => (
              <tr key={rec.product_id} className="hover:bg-amber-50/30 transition">
                <td className="py-2.5 px-3 font-bold text-gray-900">{rec.product_name}</td>
                <td className="py-2.5 px-3">{rec.current_stock} {rec.unit}</td>
                <td className="py-2.5 px-3">₹{rec.original_price}</td>
                <td className="py-2.5 px-3">
                  <span className="font-extrabold text-amber-700 bg-amber-100 px-2 py-0.5 rounded-full text-[10px]">
                    Save {rec.discount_percentage}%
                  </span>
                </td>
                <td className="py-2.5 px-3 font-extrabold text-emerald-700">₹{rec.discounted_price}</td>
                <td className="py-2.5 px-3 text-gray-500 text-[11px]">{rec.expected_velocity_lift}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default InventoryHealthPanel;
