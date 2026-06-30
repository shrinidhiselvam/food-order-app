import { Link } from 'react-router-dom'
import { useApp } from '../context/AppContext'
import { Trash2, Plus, Minus, IndianRupee, ShoppingBag } from 'lucide-react'

function Cart() {
  const { cart, cartTotal, cartCount, updateCartQuantity, removeFromCart, settings } = useApp()

  const deliveryCharges = cartTotal >= (parseFloat(settings.free_delivery_above) || 500) ? 0 : (parseFloat(settings.delivery_charges) || 30)
  const gstPercentage = parseFloat(settings.gst_percentage) || 5
  const gstAmount = cartTotal * (gstPercentage / 100)
  const grandTotal = cartTotal + gstAmount + deliveryCharges

  if (cart.length === 0) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center px-8">
        <ShoppingBag className="w-24 h-24 text-gray-300 mb-4" />
        <h2 className="text-2xl font-bold text-gray-800 mb-2">Your Cart is Empty</h2>
        <p className="text-gray-500 mb-6">Add some delicious items to your cart</p>
        <Link
          to="/menu"
          className="px-6 py-3 bg-primary-500 text-white rounded-xl font-medium hover:bg-primary-600 transition-colors"
        >
          Browse Menu
        </Link>
      </div>
    )
  }

  return (
    <div className="min-h-screen px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-8">Your Cart</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Cart Items */}
        <div className="lg:col-span-2 space-y-4">
          {cart.map((item) => (
            <CartItem
              key={item.id}
              item={item}
              onUpdateQuantity={updateCartQuantity}
              onRemove={removeFromCart}
            />
          ))}
        </div>

        {/* Order Summary */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-2xl p-6 border border-gray-100 sticky top-8">
            <h3 className="text-lg font-bold text-gray-800 mb-4">Order Summary</h3>

            <div className="space-y-3 mb-6">
              <div className="flex justify-between text-gray-600">
                <span>Subtotal ({cartCount} items)</span>
                <span className="text-gray-800 font-medium">₹{cartTotal.toFixed(2)}</span>
              </div>
              <div className="flex justify-between text-gray-600">
                <span>GST ({gstPercentage}%)</span>
                <span className="text-gray-800 font-medium">₹{gstAmount.toFixed(2)}</span>
              </div>
              <div className="flex justify-between text-gray-600">
                <span>Delivery Charges</span>
                <span className={`${deliveryCharges === 0 ? 'text-green-600 font-medium' : 'text-gray-800 font-medium'}`}>
                  {deliveryCharges === 0 ? 'FREE' : `₹${deliveryCharges.toFixed(2)}`}
                </span>
              </div>
              {deliveryCharges === 0 && (
                <p className="text-xs text-green-600">Free delivery on orders above ₹{settings.free_delivery_above || 500}</p>
              )}
              <hr className="border-gray-100" />
              <div className="flex justify-between text-lg font-bold text-gray-800">
                <span>Grand Total</span>
                <span className="text-primary-500">₹{grandTotal.toFixed(2)}</span>
              </div>
            </div>

            <Link
              to="/checkout"
              className="block w-full py-3 bg-primary-500 text-white text-center rounded-xl font-medium hover:bg-primary-600 transition-colors"
            >
              Proceed to Checkout
            </Link>

            <Link
              to="/menu"
              className="block w-full py-3 mt-3 bg-gray-100 text-gray-700 text-center rounded-xl font-medium hover:bg-gray-200 transition-colors"
            >
              Continue Shopping
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}

function CartItem({ item, onUpdateQuantity, onRemove }) {
  return (
    <div className="bg-white rounded-xl p-4 border border-gray-100 flex gap-4">
      {/* Image */}
      <div className="w-24 h-24 rounded-lg overflow-hidden bg-gray-100 flex-shrink-0">
        <img
          src={item.image_url || 'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=200'}
          alt={item.name}
          className="w-full h-full object-cover"
        />
      </div>

      {/* Details */}
      <div className="flex-1">
        <div className="flex justify-between">
          <div>
            <h4 className="font-semibold text-gray-800">{item.name}</h4>
            <span className={`text-xs px-2 py-0.5 rounded mt-1 inline-block ${
              item.food_type === 'Veg' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
            }`}>
              {item.food_type === 'Veg' ? '🥗 Veg' : '🍗 Non-Veg'}
            </span>
          </div>
          <button
            onClick={() => onRemove(item.id)}
            className="text-gray-400 hover:text-red-500 transition-colors"
          >
            <Trash2 className="w-5 h-5" />
          </button>
        </div>

        <div className="flex justify-between items-end mt-3">
          {/* Quantity Controls */}
          <div className="flex items-center gap-2">
            <button
              onClick={() => onUpdateQuantity(item.id, item.quantity - 1)}
              className="w-8 h-8 rounded-lg bg-gray-100 hover:bg-gray-200 flex items-center justify-center transition-colors"
            >
              <Minus className="w-4 h-4 text-gray-600" />
            </button>
            <span className="w-8 text-center font-medium text-gray-800">{item.quantity}</span>
            <button
              onClick={() => onUpdateQuantity(item.id, item.quantity + 1)}
              className="w-8 h-8 rounded-lg bg-primary-100 hover:bg-primary-200 flex items-center justify-center transition-colors"
            >
              <Plus className="w-4 h-4 text-primary-600" />
            </button>
          </div>

          {/* Price */}
          <div className="text-right">
            <p className="text-lg font-bold text-primary-500">₹{(item.price * item.quantity).toFixed(0)}</p>
            {item.original_price > item.price && (
              <p className="text-xs text-gray-400 line-through">
                ₹{(item.original_price * item.quantity).toFixed(0)}
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Cart
