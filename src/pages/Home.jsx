import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useApp } from '../context/AppContext'
import { supabase } from '../lib/supabase'
import FoodCard from '../components/FoodCard'
import { ChefHat, Truck, Leaf, IndianRupee, Star, Phone, MessageCircle, Search, Flame } from 'lucide-react'

function Home() {
  const { settings, addToCart } = useApp()
  const [featuredFoods, setFeaturedFoods] = useState([])
  const [todaySpecial, setTodaySpecial] = useState([])
  const [reviews, setReviews] = useState([])
  const [searchQuery, setSearchQuery] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [featuredRes, specialRes, reviewsRes] = await Promise.all([
        supabase.from('foods').select('*').eq('featured', true).eq('availability', true).limit(8),
        supabase.from('foods').select('*').eq('today_special', true).eq('availability', true).limit(4),
        supabase.from('reviews').select('*').order('created_at', { ascending: false }).limit(6)
      ])

      if (featuredRes.data) setFeaturedFoods(featuredRes.data)
      if (specialRes.data) setTodaySpecial(specialRes.data)
      if (reviewsRes.data) setReviews(reviewsRes.data)
    } catch (err) {
      console.error('Error loading data:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleAddToCart = (food) => {
    addToCart(food)
  }

  return (
    <div className="animate-fadeIn">
      {/* Hero Section */}
      <HeroSection settings={settings} />

      {/* Features */}
      <section className="px-8 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <FeatureCard icon={ChefHat} title="Home-Cooked" description="Authentic homestyle recipes" />
          <FeatureCard icon={Truck} title="Fast Delivery" description="Hot food at your door" />
          <FeatureCard icon={Leaf} title="Fresh Ingredients" description="Quality you can taste" />
          <FeatureCard icon={IndianRupee} title="Affordable" description="Value for money" />
        </div>
      </section>

      {/* Today's Special */}
      {todaySpecial.length > 0 && (
        <section className="px-8 py-8">
          <div className="flex items-center gap-3 mb-6">
            <Flame className="w-8 h-8 text-primary-500" />
            <h2 className="text-2xl font-bold text-gray-800">Today's Special</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            {todaySpecial.map(food => (
              <FoodCard key={food.id} food={food} onAddToCart={handleAddToCart} />
            ))}
          </div>
        </section>
      )}

      {/* Search Section */}
      <section className="px-8 py-8 bg-white">
        <div className="max-w-3xl mx-auto">
          <h2 className="text-xl font-bold text-gray-800 mb-4 text-center">
            Find Your Favorite Food
          </h2>
          <div className="flex gap-3">
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400 w-5 h-5" />
              <input
                type="text"
                placeholder="Search for dishes, cuisines..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-12 pr-4 py-3 rounded-xl border border-gray-200 focus:border-primary-500 focus:ring-2 focus:ring-primary-100 outline-none transition-all"
              />
            </div>
            <Link
              to={`/menu${searchQuery ? `?search=${encodeURIComponent(searchQuery)}` : ''}`}
              className="px-6 py-3 bg-primary-500 text-white rounded-xl font-medium hover:bg-primary-600 transition-colors"
            >
              Search
            </Link>
            <Link
              to="/menu"
              className="px-6 py-3 bg-gray-100 text-gray-700 rounded-xl font-medium hover:bg-gray-200 transition-colors"
            >
              View All
            </Link>
          </div>
        </div>
      </section>

      {/* Categories */}
      <section className="px-8 py-8">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">Browse Categories</h2>
        <div className="grid grid-cols-3 md:grid-cols-6 gap-4">
          {[
            { name: 'Breakfast', icon: '🥞' },
            { name: 'Lunch', icon: '🍱' },
            { name: 'Dinner', icon: '🍲' },
            { name: 'Snacks', icon: '🍿' },
            { name: 'Dessert', icon: '🍰' },
            { name: 'Beverages', icon: '🥤' }
          ].map((cat) => (
            <Link
              key={cat.name}
              to={`/menu/${cat.name}`}
              className="flex flex-col items-center gap-2 p-4 bg-white rounded-xl border border-gray-100 hover:border-primary-300 hover:shadow-md transition-all group"
            >
              <span className="text-3xl">{cat.icon}</span>
              <span className="text-sm font-medium text-gray-700 group-hover:text-primary-500">
                {cat.name}
              </span>
            </Link>
          ))}
        </div>
      </section>

      {/* Popular Items */}
      {featuredFoods.length > 0 && (
        <section className="px-8 py-8">
          <div className="flex items-center gap-3 mb-6">
            <Star className="w-8 h-8 text-primary-500" />
            <h2 className="text-2xl font-bold text-gray-800">Popular Items</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            {featuredFoods.map(food => (
              <FoodCard key={food.id} food={food} onAddToCart={handleAddToCart} />
            ))}
          </div>
          <div className="text-center mt-8">
            <Link
              to="/menu"
              className="px-8 py-3 bg-primary-500 text-white rounded-xl font-medium hover:bg-primary-600 transition-colors"
            >
              View All Menu
            </Link>
          </div>
        </section>
      )}

      {/* Reviews */}
      {reviews.length > 0 && (
        <section className="px-8 py-8 bg-white">
          <div className="flex items-center gap-3 mb-6">
            <Star className="w-8 h-8 text-primary-500" />
            <h2 className="text-2xl font-bold text-gray-800">What Our Customers Say</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {reviews.map((review) => (
              <ReviewCard key={review.id} review={review} />
            ))}
          </div>
        </section>
      )}

      {/* Footer */}
      <Footer settings={settings} />
    </div>
  )
}

function HeroSection({ settings }) {
  const phone = settings.phone_number || '+91 9876543210'
  const whatsapp = settings.whatsapp_number || ''

  return (
    <div className="relative h-96 overflow-hidden rounded-b-3xl">
      <img
        src="https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg?auto=compress&cs=tinysrgb&w=1200"
        alt="Hero"
        className="w-full h-full object-cover"
      />
      <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/40 to-transparent" />
      <div className="absolute bottom-0 left-0 right-0 p-12">
        <h1 className="text-4xl md:text-5xl font-bold text-white mb-3">
          {settings.business_name || 'Home Kitchen'}
        </h1>
        <p className="text-lg text-white/90 mb-6">
          {settings.business_tagline || 'Delicious Home-Cooked Food Delivered to Your Door'}
        </p>
        <div className="flex gap-4">
          <a
            href={`tel:${phone}`}
            className="flex items-center gap-2 px-6 py-3 bg-white text-primary-500 rounded-full font-medium hover:bg-gray-100 transition-colors"
          >
            <Phone className="w-5 h-5" />
            Call Now
          </a>
          {whatsapp && (
            <a
              href={`https://wa.me/${whatsapp.replace(/[^0-9]/g, '')}`}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 px-6 py-3 bg-green-500 text-white rounded-full font-medium hover:bg-green-600 transition-colors"
            >
              <MessageCircle className="w-5 h-5" />
              WhatsApp
            </a>
          )}
        </div>
      </div>
    </div>
  )
}

function FeatureCard({ icon: Icon, title, description }) {
  return (
    <div className="flex flex-col items-center gap-3 p-6 bg-white rounded-xl border border-gray-100 hover:shadow-md transition-shadow text-center">
      <div className="w-14 h-14 bg-primary-100 rounded-full flex items-center justify-center">
        <Icon className="w-7 h-7 text-primary-500" />
      </div>
      <h3 className="font-semibold text-gray-800">{title}</h3>
      <p className="text-sm text-gray-500">{description}</p>
    </div>
  )
}

function ReviewCard({ review }) {
  return (
    <div className="p-5 bg-gray-50 rounded-xl border border-gray-100">
      <div className="flex items-center gap-3 mb-3">
        <div className="w-10 h-10 bg-gradient-to-br from-primary-400 to-primary-600 rounded-full flex items-center justify-center text-white font-bold">
          {review.customer_name?.[0]?.toUpperCase() || 'A'}
        </div>
        <div>
          <p className="font-medium text-gray-800">{review.customer_name}</p>
          <div className="flex text-yellow-400">
            {Array.from({ length: review.rating }).map((_, i) => (
              <Star key={i} className="w-4 h-4 fill-current" />
            ))}
          </div>
        </div>
      </div>
      <p className="text-gray-600 text-sm italic">"{review.review_text}"</p>
    </div>
  )
}

function Footer({ settings }) {
  return (
    <div className="bg-gray-900 text-white px-8 py-12">
      <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-8">
        <div>
          <h3 className="text-xl font-bold text-primary-400 mb-4">
            {settings.business_name || 'Home Kitchen'}
          </h3>
          <p className="text-gray-400 text-sm">
            {settings.business_address || '123, Food Street, City Center'}
          </p>
        </div>
        <div>
          <h4 className="font-semibold mb-4">Contact Us</h4>
          <p className="text-gray-400 text-sm">{settings.phone_number}</p>
          {settings.whatsapp_number && (
            <p className="text-gray-400 text-sm">{settings.whatsapp_number}</p>
          )}
          {settings.business_email && (
            <p className="text-gray-400 text-sm">{settings.business_email}</p>
          )}
        </div>
        <div>
          <h4 className="font-semibold mb-4">Follow Us</h4>
          <div className="flex gap-4">
            {settings.instagram_link && (
              <a href={settings.instagram_link} target="_blank" rel="noopener noreferrer" className="text-gray-400 hover:text-primary-400">
                Instagram
              </a>
            )}
            {settings.facebook_link && (
              <a href={settings.facebook_link} target="_blank" rel="noopener noreferrer" className="text-gray-400 hover:text-primary-400">
                Facebook
              </a>
            )}
          </div>
        </div>
      </div>
      <div className="text-center mt-8 pt-8 border-t border-gray-800">
        <p className="text-gray-500 text-sm">
          © 2024 {settings.business_name || 'Home Kitchen'}. All rights reserved.
        </p>
      </div>
    </div>
  )
}

export default Home
