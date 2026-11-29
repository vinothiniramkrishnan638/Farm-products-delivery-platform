import { useState } from "react";
import { Link } from "react-router-dom";
import { useCart } from "../../context/CartContext";

const AiRecommendationCard = ({ product }) => {
  const [adding, setAdding] = useState(false);
  const [added, setAdded] = useState(false);
  const { addToCart } = useCart();

  const handleAddToCart = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    try {
      setAdding(true);
      await addToCart(product.id, 1);
      setAdded(true);
      setTimeout(() => setAdded(false), 1600);
    } catch (err) {
      setAdded(false);
    } finally {
      setAdding(false);
    }
  };

  return (
    <div className="bg-white rounded-2xl border border-emerald-100/90 shadow-sm hover:shadow-md transition-all duration-300 flex flex-col overflow-hidden group relative">
      {/* AI Match Badge */}
      <div className="absolute top-2.5 left-2.5 z-10 flex items-center gap-1 bg-gradient-to-r from-emerald-600 to-green-600 text-white text-[11px] font-bold px-2.5 py-0.5 rounded-full shadow-xs">
        <span>✨</span>
        <span>{product.match_percentage}% Match</span>
      </div>

      {/* Image Thumbnail Link */}
      <Link to={`/product/${product.id}`} className="w-full h-36 bg-gray-50 flex items-center justify-center overflow-hidden relative block">
        {product.product_image ? (
          <img
            src={product.product_image}
            alt={product.product_name}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
          />
        ) : (
          <div className="text-3xl text-gray-300">🌱</div>
        )}
      </Link>

      {/* Content */}
      <div className="p-3.5 flex flex-col flex-1 justify-between">
        <div>
          {/* Reason Badge */}
          <span className="inline-block text-[10px] uppercase font-semibold tracking-wider text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded-md mb-1.5 border border-emerald-100">
            {product.recommendation_reason || "AI Recommended"}
          </span>

          <Link to={`/product/${product.id}`} className="block">
            <h4 className="text-sm font-bold text-gray-800 group-hover:text-emerald-700 transition-colors line-clamp-1 leading-snug">
              {product.product_name}
            </h4>
          </Link>
          <p className="text-[11px] text-gray-400 mt-0.5 line-clamp-1">{product.description || product.category_name}</p>
        </div>

        <div className="flex items-center justify-between mt-3 pt-2.5 border-t border-gray-100">
          <div>
            <span className="text-emerald-700 font-extrabold text-sm">₹{product.price}</span>
            <span className="text-gray-400 text-[11px] font-normal ml-0.5">/{product.unit}</span>
          </div>

          <button
            onClick={handleAddToCart}
            disabled={adding || product.stock <= 0}
            className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all duration-200 flex items-center gap-1 cursor-pointer ${
              added
                ? "bg-green-600 text-white scale-95"
                : "bg-emerald-50 hover:bg-emerald-600 text-emerald-800 hover:text-white border border-emerald-200 hover:border-transparent active:scale-95"
            }`}
          >
            {added ? (
              <>
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                </svg>
                <span>Added</span>
              </>
            ) : adding ? (
              <span>...</span>
            ) : (
              <>
                <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                </svg>
                <span>Add</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default AiRecommendationCard;
