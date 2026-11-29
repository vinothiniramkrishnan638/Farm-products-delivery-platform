import { useState } from "react";

const ForecastTrendChart = ({ data }) => {
  const [hoveredPoint, setHoveredPoint] = useState(null);

  if (!data || data.length === 0) {
    return <div className="text-gray-400 text-xs text-center py-10">No forecast data available.</div>;
  }

  // Calculate scaling for SVG
  const maxRevenue = Math.max(...data.map((d) => d.predicted_revenue), 1000);
  const chartHeight = 180;
  const chartWidth = 520;
  const paddingX = 40;
  const paddingY = 25;

  const getX = (index) => paddingX + (index / (data.length - 1)) * (chartWidth - paddingX * 2);
  const getY = (val) => chartHeight - paddingY - (val / maxRevenue) * (chartHeight - paddingY * 2);

  const points = data.map((d, i) => `${getX(i)},${getY(d.predicted_revenue)}`).join(" ");
  const areaPath = `${points} ${getX(data.length - 1)},${chartHeight - paddingY} ${getX(0)},${chartHeight - paddingY}`;

  return (
    <div className="bg-white rounded-2xl border border-gray-200/80 p-5 shadow-xs">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
        <div>
          <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2">
            <span>📈</span> 7-Day Predicted Revenue Curve
          </h3>
          <p className="text-xs text-gray-400 mt-0.5">
            Machine Learning regression factoring day-of-week demand & weekend lifts
          </p>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <span className="flex items-center gap-1.5 text-gray-600 font-medium">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-600"></span> Predicted Revenue (₹)
          </span>
          <span className="flex items-center gap-1.5 text-gray-400">
            <span className="w-2.5 h-2.5 rounded-full bg-amber-400"></span> Weekend Surge
          </span>
        </div>
      </div>

      <div className="relative overflow-x-auto no-scrollbar">
        <svg viewBox={`0 0 ${chartWidth} ${chartHeight}`} className="w-full h-48 select-none">
          <defs>
            <linearGradient id="forecastGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#059669" stopOpacity="0.35" />
              <stop offset="100%" stopColor="#059669" stopOpacity="0.0" />
            </linearGradient>
          </defs>

          {/* Grid horizontal lines */}
          {[0.25, 0.5, 0.75, 1.0].map((ratio, idx) => {
            const y = chartHeight - paddingY - ratio * (chartHeight - paddingY * 2);
            return (
              <g key={idx}>
                <line x1={paddingX} y1={y} x2={chartWidth - paddingX} y2={y} stroke="#f1f5f9" strokeDasharray="3 3" />
                <text x={paddingX - 6} y={y + 3} textAnchor="end" className="text-[9px] fill-gray-400 font-mono">
                  ₹{Math.round(maxRevenue * ratio)}
                </text>
              </g>
            );
          })}

          {/* Shaded Area */}
          <polygon points={areaPath} fill="url(#forecastGradient)" />

          {/* Main Curve Line */}
          <polyline fill="none" stroke="#059669" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" points={points} />

          {/* Interactive Data Points */}
          {data.map((d, i) => {
            const cx = getX(i);
            const cy = getY(d.predicted_revenue);
            const isWeekend = d.is_weekend;
            const isHovered = hoveredPoint?.date === d.date;

            return (
              <g key={d.date} className="cursor-pointer" onMouseEnter={() => setHoveredPoint(d)} onMouseLeave={() => setHoveredPoint(null)}>
                {/* Vertical hover indicator */}
                {isHovered && (
                  <line x1={cx} y1={paddingY} x2={cx} y2={chartHeight - paddingY} stroke="#059669" strokeWidth="1" strokeDasharray="2 2" />
                )}

                <circle
                  cx={cx}
                  cy={cy}
                  r={isHovered ? 6 : (isWeekend ? 4.5 : 3.5)}
                  fill={isWeekend ? "#f59e0b" : "#059669"}
                  stroke="#ffffff"
                  strokeWidth="2"
                  className="transition-all duration-150"
                />

                {/* Day label */}
                <text
                  x={cx}
                  y={chartHeight - 8}
                  textAnchor="middle"
                  className={`text-[10px] font-semibold ${isWeekend ? "fill-amber-600 font-bold" : "fill-gray-500"}`}
                >
                  {d.day_name}
                </text>
              </g>
            );
          })}
        </svg>

        {/* Hover Tooltip Box */}
        {hoveredPoint && (
          <div className="absolute top-2 right-4 bg-gray-900/95 backdrop-blur-sm text-white px-3 py-2 rounded-xl text-xs shadow-xl pointer-events-none animate-in fade-in duration-150 border border-gray-800">
            <p className="font-bold text-emerald-400">
              {hoveredPoint.day_name}, {hoveredPoint.date}
            </p>
            <div className="mt-1 space-y-0.5 text-[11px] text-gray-200">
              <p>Predicted Revenue: <span className="font-extrabold text-white">₹{hoveredPoint.predicted_revenue}</span></p>
              <p>Projected Units: <span className="font-bold text-white">{hoveredPoint.predicted_units}</span></p>
              <p>Seasonality Lift: <span className="text-amber-300">{Math.round(hoveredPoint.seasonality_factor * 100)}%</span></p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ForecastTrendChart;
