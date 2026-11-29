import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { getFarmRescueDeals } from "../../api/aiApi";
import { useCart } from "../../context/CartContext";

const FarmRescueDeals = () => {
  const [deals, setDeals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [addingId, setAddingId] = useState(null);
  const [addedId, setAddedId] = useState(null);
  const { addToCart } = useCart();

  useEffect(() => {
    loadDeals();
  }, []);

  const loadDeals = async () => {
    try {
      setLoading(true);
      const res = await getFarmRescueDeals();
      if (res.data) {
        setDeals(res.data);
      }
    } catch (err) {
      setDeals([]);
    } finally {
      setLoading(false);
    }
  };

  const handleAddToCart = async (e, product) => {
    e.preventDefault();
    e.stopPropagation();
    try {
      setAddingId(product.product_id);
      await addToCart(product.product_id, 1);
      setAddedId(product.product_id);
      setTimeout(() => setAddedId(null), 1600);
    } catch (err) {
      setAddedId(null);
    } finally {
      setAddingId(null);
    }
  };

  if (loading || deals.length === 0) return null;

  return (
    <section className="my-8 bg-gradient-to-r from-amber-500/10 via-emerald-500/10 to-green-600/10 border border-amber-300/60 rounded-3xl p-5 sm:p-6 shadow-xs relative overflow-hidden">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-5">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xl">🌾</span>
            <h2 className="text-lg sm:text-xl font-extrabold text-gray-900 tracking-tight">
              Daily Farm Rescue — Zero Waste Deals
            </h2>
            <span className="text-[10px] font-black uppercase tracking-wider bg-amber-600 text-white px-2 py-0.5 rounded-full shadow-2xs">
              Save Up to 25%
            </span>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Fresh harvest surplus directly from local farmers at promotional markdowns. Support zero food waste!
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {deals.slice(0, 4).map((deal) => {
          const isAdding = addingId === deal.product_id;
          const isAdded = addedId === deal.product_id;

          return (
            <div
              key={deal.product_id}
              className="bg-white rounded-2xl border border-amber-200/80 shadow-xs hover:shadow-md transition-all duration-300 flex flex-col justify-between overflow-hidden group"
            >
              <div className="relative">
                {/* Discount Badge */}
                <div className="absolute top-2.5 left-2.5 z-10 bg-amber-500 text-white font-black text-[10px] px-2 py-0.5 rounded-full shadow-xs">
                  {deal.discount_percentage}% OFF
                </div>

                <Link
                  to={`/product/${deal.product_id}`}
                  className="w-full h-32 bg-gray-50 flex items-center justify-center overflow-hidden block"
                >
                  {deal.product_image ? (
                    <img
                      src={deal.product_image}
                      alt={deal.product_name}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                    />
                  ) : (
                    <div className="text-3xl text-gray-300">🌿</div>
                  )}
                </Link>
              </div>

              <div className="p-3 flex flex-col flex-1 justify-between">
                <div>
                  <span className="text-[9px] uppercase font-bold text-amber-800 bg-amber-50 px-1.5 py-0.5 rounded">
                    Harvest Surplus
                  </span>
                  <Link to={`/product/${deal.product_id}`} className="block mt-1">
                    <h4 className="text-xs sm:text-sm font-bold text-gray-800 group-hover:text-emerald-700 transition line-clamp-1">
                      {deal.product_name}
                    </h4>
                  </Link>
                </div>

                <div className="flex items-center justify-between mt-3 pt-2 border-t border-gray-100">
                  <div>
                    <span className="text-xs text-gray-400 line-through mr-1.5">₹{deal.original_price}</span>
                    <span className="text-sm font-black text-emerald-700">₹{deal.discounted_price}</span>
                    <span className="text-[10px] text-gray-400 ml-0.5">/{deal.unit}</span>
                  </div>

                  <button
                    onClick={(e) => handleAddToCart(e, deal)}
                    disabled={isAdding || deal.available_stock <= 0}
                    className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all duration-200 flex items-center gap-1 cursor-pointer ${
                      isAdded
                        ? "bg-green-600 text-white scale-95"
                        : "bg-amber-500 hover:bg-amber-600 text-white shadow-2xs hover:shadow-xs active:scale-95"
                    }`}
                  >
                    {isAdded ? (
                      <span>✓ Added</span>
                    ) : isAdding ? (
                      <span>...</span>
                    ) : (
                      <span>Rescue</span>
                    )}
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};

export default FarmRescueDeals;
