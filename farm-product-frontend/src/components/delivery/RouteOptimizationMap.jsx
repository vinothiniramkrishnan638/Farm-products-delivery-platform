import { useState, useEffect } from "react";
import { getOptimizedDeliveryRoute } from "../../api/aiApi";

/**
 * Interactive Route Optimization & Turn-by-Turn Delivery Sequence Component
 * Renders TSP-optimized waypoints, interactive route line visualizer, and navigation cards.
 */
const RouteOptimizationMap = () => {
  const [routePlan, setRoutePlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedStop, setSelectedStop] = useState(null);

  useEffect(() => {
    fetchRoute();
  }, []);

  const fetchRoute = async () => {
    try {
      setLoading(true);
      setError("");
      const res = await getOptimizedDeliveryRoute();
      setRoutePlan(res.data);
      if (res.data.stops && res.data.stops.length > 0) {
        setSelectedStop(res.data.stops[0]);
      }
    } catch (err) {
      setError("Unable to compute route optimization. Please ensure delivery partner credentials.");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-2xl border border-gray-100 p-6 text-center shadow-xs">
        <div className="animate-spin w-8 h-8 border-3 border-emerald-600 border-t-transparent rounded-full mx-auto mb-3" />
        <p className="text-xs font-semibold text-gray-500">
          AI Route Optimizer calculating 2-Opt TSP shortest path & ETAs...
        </p>
      </div>
    );
  }

  if (error || !routePlan || routePlan.stops.length === 0) {
    return (
      <div className="bg-amber-50 rounded-2xl border border-amber-200 p-5 text-amber-800 text-xs">
        <div className="flex items-center justify-between">
          <span className="font-bold">⚠️ {error || "No active delivery stops to optimize right now."}</span>
          <button
            onClick={fetchRoute}
            className="px-3 py-1 bg-amber-600 text-white font-bold rounded-lg hover:bg-amber-700 cursor-pointer"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-3xl border border-emerald-100 shadow-sm p-5 space-y-6">
      {/* Header & Efficiency Badges */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 border-b border-gray-100 pb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xl">🗺️</span>
            <h2 className="text-base font-extrabold text-gray-900 font-heading">
              AI Smart Delivery Route & Fuel Optimizer
            </h2>
            <span className="text-[10px] bg-emerald-600 text-white font-bold px-2.5 py-0.5 rounded-full uppercase tracking-wider">
              2-Opt TSP Solver
            </span>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Dispatch Origin: <strong className="text-gray-700">{routePlan.hub.name}</strong> ({routePlan.hub.city})
          </p>
        </div>

        <button
          onClick={fetchRoute}
          className="text-xs bg-emerald-50 hover:bg-emerald-100 text-emerald-800 font-bold px-3 py-1.5 rounded-xl border border-emerald-200 transition flex items-center gap-1 self-start md:self-auto cursor-pointer"
        >
          <span>⚡</span> Re-calculate Optimal Path
        </button>
      </div>

      {/* KPI Efficiency Metrics Ribbon */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-emerald-50/80 rounded-2xl p-3 border border-emerald-100 text-center">
          <p className="text-[11px] font-bold text-emerald-700 uppercase tracking-wider">Optimized Distance</p>
          <p className="text-lg font-black text-emerald-900 mt-0.5">{routePlan.optimized_distance_km} km</p>
          <span className="text-[10px] text-emerald-600 font-medium">vs {routePlan.unoptimized_distance_km} km raw</span>
        </div>

        <div className="bg-green-50/80 rounded-2xl p-3 border border-green-100 text-center">
          <p className="text-[11px] font-bold text-green-700 uppercase tracking-wider">Distance Saved</p>
          <p className="text-lg font-black text-green-900 mt-0.5">{routePlan.distance_saved_km} km</p>
          <span className="text-[10px] text-green-600 font-bold">{routePlan.percentage_distance_saved}% reduction</span>
        </div>

        <div className="bg-teal-50/80 rounded-2xl p-3 border border-teal-100 text-center">
          <p className="text-[11px] font-bold text-teal-700 uppercase tracking-wider">Fuel & Green Impact</p>
          <p className="text-lg font-black text-teal-900 mt-0.5">{routePlan.fuel_saved_liters} L Saved</p>
          <span className="text-[10px] text-teal-600 font-medium">{routePlan.co2_saved_kg} kg CO2 avoided</span>
        </div>

        <div className="bg-blue-50/80 rounded-2xl p-3 border border-blue-100 text-center">
          <p className="text-[11px] font-bold text-blue-700 uppercase tracking-wider">Est. Completion Time</p>
          <p className="text-lg font-black text-blue-900 mt-0.5">{routePlan.estimated_total_time_mins} mins</p>
          <span className="text-[10px] text-blue-600 font-medium">{routePlan.total_stops} drop-offs scheduled</span>
        </div>
      </div>

      {/* Visual Spatial Route Preview (Schematic Interactive Canvas) */}
      <div className="bg-gradient-to-br from-slate-900 to-slate-800 rounded-2xl p-4 text-white relative overflow-hidden">
        <div className="flex items-center justify-between mb-3 text-xs">
          <span className="font-bold flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
            Live Delivery Sequence Visualizer
          </span>
          <span className="text-[11px] text-slate-400">Click a waypoint to inspect customer details</span>
        </div>

        {/* Horizontal Waypoint Track */}
        <div className="flex items-center gap-2 overflow-x-auto py-4 px-2 no-scrollbar">
          {/* Hub Start Node */}
          <div className="flex-shrink-0 flex flex-col items-center">
            <div className="w-10 h-10 rounded-2xl bg-amber-500 text-slate-900 font-black flex items-center justify-center text-sm shadow-md border-2 border-amber-300">
              HUB
            </div>
            <span className="text-[10px] text-amber-300 font-bold mt-1.5">Agro Center</span>
          </div>

          {/* Sequential Waypoint Steps */}
          {routePlan.stops.map((stop) => {
            const isSelected = selectedStop?.order_id === stop.order_id;
            return (
              <div key={stop.order_id} className="flex items-center">
                {/* Connector Line */}
                <div className="w-8 h-0.5 bg-emerald-500/50 flex-shrink-0" />

                {/* Stop Node */}
                <button
                  onClick={() => setSelectedStop(stop)}
                  className={`flex-shrink-0 flex flex-col items-center transition cursor-pointer ${
                    isSelected ? "scale-110" : "hover:scale-105"
                  }`}
                >
                  <div
                    className={`w-9 h-9 rounded-2xl font-bold flex items-center justify-center text-xs shadow-md border-2 transition ${
                      isSelected
                        ? "bg-emerald-500 text-white border-white ring-2 ring-emerald-400"
                        : "bg-slate-700 text-slate-200 border-slate-600 hover:border-emerald-400"
                    }`}
                  >
                    #{stop.sequence_number}
                  </div>
                  <span className="text-[10px] text-slate-300 font-medium mt-1 truncate max-w-[70px]">
                    {stop.village || stop.customer_name.split(" ")[0]}
                  </span>
                  <span className="text-[9px] text-emerald-400 font-bold">{stop.estimated_arrival}</span>
                </button>
              </div>
            );
          })}
        </div>
      </div>

      {/* Selected Stop Details & Turn-by-Turn Card */}
      {selectedStop && (
        <div className="bg-emerald-50/50 rounded-2xl border border-emerald-200 p-4 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="bg-emerald-700 text-white text-[11px] font-black px-2 py-0.5 rounded-lg">
                Stop #{selectedStop.sequence_number} of {routePlan.total_stops}
              </span>
              <span className="font-extrabold text-sm text-gray-900">{selectedStop.customer_name}</span>
              <span className="text-xs text-gray-500">({selectedStop.order_id})</span>
            </div>
            <p className="text-xs text-gray-700 font-medium">
              📍 {selectedStop.address_line}, {selectedStop.village} - {selectedStop.pincode}
            </p>
            <div className="flex items-center gap-4 text-xs text-gray-600 pt-1">
              <span>⏱️ ETA: <strong className="text-emerald-800">{selectedStop.estimated_arrival}</strong></span>
              <span>📏 Leg: <strong>{selectedStop.leg_distance_km} km</strong> ({selectedStop.estimated_travel_mins}m ride)</span>
              <span>📦 <strong>{selectedStop.item_count} items</strong> (₹{selectedStop.total_amount})</span>
            </div>
          </div>

          <div className="flex items-center gap-2 w-full md:w-auto">
            {selectedStop.customer_phone && (
              <a
                href={`tel:${selectedStop.customer_phone}`}
                className="flex-1 md:flex-initial text-xs bg-white text-gray-800 font-bold px-3 py-2 rounded-xl border border-gray-200 hover:bg-gray-50 transition text-center"
              >
                📞 Call Customer
              </a>
            )}
            <a
              href={selectedStop.directions_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex-1 md:flex-initial text-xs bg-emerald-600 hover:bg-emerald-700 text-white font-bold px-4 py-2 rounded-xl shadow-xs transition flex items-center justify-center gap-1.5"
            >
              <span>🧭</span>
              <span>Google Maps Navigation</span>
            </a>
          </div>
        </div>
      )}

      {/* Turn-by-Turn Waypoints Table */}
      <div className="border border-gray-100 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 bg-gray-50/80 border-b border-gray-100 flex items-center justify-between">
          <h3 className="text-xs font-bold text-gray-700 uppercase tracking-wider">
            Optimized Dispatch Manifest (Turn-by-Turn Order)
          </h3>
          <span className="text-[11px] text-gray-400 font-medium">Sorted by TSP shortest traversal</span>
        </div>
        <div className="overflow-x-auto no-scrollbar">
          <table className="w-full text-left text-xs">
            <thead className="bg-gray-50/50 text-gray-500 border-b border-gray-100 font-semibold">
              <tr>
                <th className="py-2.5 px-3">Seq</th>
                <th className="py-2.5 px-3">Order ID</th>
                <th className="py-2.5 px-3">Customer & Address</th>
                <th className="py-2.5 px-3">Leg Dist</th>
                <th className="py-2.5 px-3">Cumul. Dist</th>
                <th className="py-2.5 px-3">Est. Arrival</th>
                <th className="py-2.5 px-3">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 text-gray-700">
              {routePlan.stops.map((stop) => (
                <tr
                  key={stop.order_id}
                  onClick={() => setSelectedStop(stop)}
                  className={`hover:bg-emerald-50/30 transition cursor-pointer ${
                    selectedStop?.order_id === stop.order_id ? "bg-emerald-50/60 font-semibold" : ""
                  }`}
                >
                  <td className="py-2.5 px-3">
                    <span className="w-5 h-5 rounded-full bg-emerald-100 text-emerald-800 text-[10px] font-black inline-flex items-center justify-center">
                      {stop.sequence_number}
                    </span>
                  </td>
                  <td className="py-2.5 px-3 font-bold text-gray-900">{stop.order_id}</td>
                  <td className="py-2.5 px-3">
                    <div className="font-bold text-gray-800">{stop.customer_name}</div>
                    <div className="text-[11px] text-gray-400">{stop.village || stop.address_line}</div>
                  </td>
                  <td className="py-2.5 px-3 font-semibold">{stop.leg_distance_km} km</td>
                  <td className="py-2.5 px-3 text-gray-500">{stop.cumulative_distance_km} km</td>
                  <td className="py-2.5 px-3 font-bold text-emerald-700">{stop.estimated_arrival}</td>
                  <td className="py-2.5 px-3">
                    <a
                      href={stop.directions_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-[11px] text-emerald-700 hover:text-emerald-900 font-bold underline"
                      onClick={(e) => e.stopPropagation()}
                    >
                      Navigate ↗
                    </a>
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

export default RouteOptimizationMap;
