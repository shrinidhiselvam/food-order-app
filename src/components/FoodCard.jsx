import { Plus } from 'lucide-react'

function FoodCard({ food, onAddToCart }) {
  const isAvailable = food.availability && food.quantity_available > 0
  const hasDiscount = food.offer_price > 0 && food.offer_price < food.price
  const discountPercent = hasDiscount
    ? Math.round(((food.price - food.offer_price) / food.price) * 100)
    : 0

  return (
    <div className="bg-white rounded-2xl overflow-hidden border border-gray-100 hover:shadow-lg transition-all group">
      {/* Image */}
      <div className="relative h-40 overflow-hidden">
        <img
          src={food.image_url || 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=500'}
          alt={food.name}
          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
        />
        {/* Badges */}
        <div className="absolute top-3 left-3 right-3 flex justify-between items-start">
          <span className={`px-2 py-1 rounded-md text-xs font-medium ${
            food.food_type === 'Veg'
              ? 'bg-green-500/90 text-white'
              : 'bg-red-500/90 text-white'
          }`}>
            {food.food_type === 'Veg' ? '🥗 Veg' : '🍗 Non-Veg'}
          </span>
          {food.today_special && (
            <span className="px-3 py-1 rounded-full bg-primary-500 text-white text-xs font-medium flex items-center gap-1">
              🔥 Special
            </span>
          )}
        </div>
      </div>

      {/* Content */}
      <div className="p-4">
        <h4 className="font-semibold text-gray-800 truncate">{food.name}</h4>
        <p className="text-sm text-gray-500 mt-1 line-clamp-2 h-10">
          {food.description?.slice(0, 60)}...
        </p>

        {/* Price & Rating */}
        <div className="flex justify-between items-center mt-3">
          <div className="flex items-baseline gap-2">
            <span className="text-lg font-bold text-primary-500">
              ₹{Math.round(hasDiscount ? food.offer_price : food.price)}
            </span>
            {hasDiscount && (
              <span className="text-sm text-gray-400 line-through">
                ₹{Math.round(food.price)}
              </span>
            )}
          </div>
          <div className="flex items-center gap-1 text-yellow-500">
            <span>⭐</span>
            <span className="text-sm text-gray-600">{food.rating?.toFixed(1) || '4.0'}</span>
          </div>
        </div>

        {/* Prep Time & Add Button */}
        <div className="flex justify-between items-center mt-3">
          <span className="text-sm text-gray-400">
            ⏱️ {food.preparation_time || 30} mins
          </span>
          <button
            onClick={() => onAddToCart(food)}
            disabled={!isAvailable}
            className={`flex items-center gap-1 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
              isAvailable
                ? 'bg-primary-500 text-white hover:bg-primary-600'
                : 'bg-gray-200 text-gray-400 cursor-not-allowed'
            }`}
          >
            <Plus className="w-4 h-4" />
            Add
          </button>
        </div>
      </div>
    </div>
  )
}

export default FoodCard
