import { useState, useEffect } from "react";
import { getPersonalizedRecommendations } from "../../api/aiApi";
import AiRecommendationCard from "./AiRecommendationCard";

const PersonalizedRecommendations = () => {
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadRecommendations();
  }, []);

  const loadRecommendations = async () => {
    try {
      setLoading(true);
      const res = await getPersonalizedRecommendations(4);
      if (res.data) {
        setRecommendations(res.data);
      }
    } catch (err) {
      // Graceful fallback - hide section if error occurs
      setRecommendations([]);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="my-8">
        <div className="h-6 w-48 bg-gray-200 animate-pulse rounded-md mb-4"></div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-56 bg-gray-100 animate-pulse rounded-2xl"></div>
          ))}
        </div>
      </div>
    );
  }

  if (recommendations.length === 0) {
    return null;
  }

  return (
    <section className="my-8 bg-gradient-to-br from-emerald-50/60 via-white to-green-50/40 border border-emerald-100 rounded-3xl p-5 sm:p-6 shadow-xs">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-5">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-lg sm:text-xl font-extrabold text-gray-900 tracking-tight flex items-center gap-2">
              <span>🌾</span>
              Recommended For You
            </h2>
            <span className="text-[10px] font-bold uppercase tracking-wider bg-emerald-600 text-white px-2 py-0.5 rounded-full shadow-2xs">
              AI Smart Match
            </span>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            Personalized organic farm selections based on your shopping preferences & dietary habits
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {recommendations.map((product) => (
          <AiRecommendationCard key={product.id} product={product} />
        ))}
      </div>
    </section>
  );
};

export default PersonalizedRecommendations;
