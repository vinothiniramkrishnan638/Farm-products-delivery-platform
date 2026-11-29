import { Link } from "react-router-dom";

const StockoutAlertPanel = ({ alerts }) => {
  if (!alerts || alerts.length === 0) {
    return (
      <div className="bg-emerald-50/70 border border-emerald-200 rounded-2xl p-4 flex items-center gap-3">
        <span className="text-2xl">✅</span>
        <div>
          <h4 className="text-xs font-bold text-emerald-900">Inventory Levels Healthy</h4>
          <p className="text-[11px] text-emerald-700 mt-0.5">
            All active farm products have sufficient inventory to satisfy predicted 7-day demand.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl border border-amber-200/90 p-5 shadow-xs">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span className="text-xl">⚠️</span>
          <div>
            <h3 className="text-sm font-bold text-gray-800">
              Predictive Stockout Alerts ({alerts.length})
            </h3>
            <p className="text-xs text-gray-400">
              Products where 7-day predicted demand exceeds current warehouse stock
            </p>
          </div>
        </div>
        <Link
          to="/admin/dashboard/products"
          className="text-xs bg-amber-50 hover:bg-amber-100 text-amber-800 font-semibold px-3 py-1.5 rounded-xl border border-amber-200 transition"
        >
          Manage Inventory ➔
        </Link>
      </div>

      <div className="space-y-2.5">
        {alerts.map((alert) => (
          <div
            key={alert.product_id}
            className="flex items-center justify-between p-3 rounded-xl bg-amber-50/50 border border-amber-100 hover:bg-amber-50 transition"
          >
            <div>
              <div className="flex items-center gap-2">
                <p className="text-xs font-bold text-gray-800">{alert.product_name}</p>
                <span
                  className={`text-[9px] font-extrabold uppercase px-1.5 py-0.5 rounded-md ${
                    alert.urgency === "High"
                      ? "bg-red-100 text-red-700 border border-red-200"
                      : "bg-amber-100 text-amber-800"
                  }`}
                >
                  {alert.urgency} Risk
                </span>
              </div>
              <p className="text-[11px] text-gray-500 mt-0.5">
                Current Stock: <span className="font-semibold text-gray-700">{alert.current_stock} {alert.unit}</span> |
                Predicted 7D: <span className="font-semibold text-gray-700">{alert.predicted_7d_demand} {alert.unit}</span>
              </p>
            </div>

            <div className="text-right">
              <span className="text-[10px] text-gray-400 block">Suggested Restock</span>
              <span className="text-xs font-extrabold text-amber-700">
                +{alert.suggested_restock} {alert.unit}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default StockoutAlertPanel;
