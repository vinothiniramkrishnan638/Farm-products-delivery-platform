import { useState, useEffect } from "react";
import { getFrequentlyBoughtTogether } from "../../api/aiApi";
import AiRecommendationCard from "./AiRecommendationCard";

const FrequentlyBoughtTogether = ({ productId }) => {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (productId) {
      loadFrequentlyBought();
    }
  }, [productId]);

  const loadFrequentlyBought = async () => {
    try {
      setLoading(true);
      const res = await getFrequentlyBoughtTogether(productId, 3);
      if (res.data) {
        setItems(res.data);
      }
    } catch (err) {
      setItems([]);
    } finally {
      setLoading(false);
    }
  };

  if (loading || items.length === 0) return null;

  return (
    <div className="mt-10 pt-8 border-t border-gray-100">
      <div className="flex items-center gap-2 mb-4">
        <h3 className="text-base sm:text-lg font-bold text-gray-900 flex items-center gap-2">
          <span>🧺</span> Frequently Paired Together
        </h3>
        <span className="text-[10px] bg-green-100 text-green-800 font-semibold px-2 py-0.5 rounded-full">
          AI Basket Match
        </span>
      </div>
      <p className="text-xs text-gray-500 -mt-2 mb-4">
        Customers who ordered this item also frequently enjoyed these farm pairings:
      </p>

      <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
        {items.map((prod) => (
          <AiRecommendationCard key={prod.id} product={prod} />
        ))}
      </div>
    </div>
  );
};

export default FrequentlyBoughtTogether;
