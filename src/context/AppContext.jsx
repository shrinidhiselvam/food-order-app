import { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { supabase } from '../lib/supabase'

const AppContext = createContext()

export function AppProvider({ children }) {
  const [cart, setCart] = useState([])
  const [settings, setSettings] = useState({})
  const [customerInfo, setCustomerInfo] = useState({
    name: '',
    phone: '',
    email: '',
    address: '',
    landmark: '',
    pincode: ''
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadSettings()
    const savedCart = localStorage.getItem('homefood_cart')
    if (savedCart) {
      try {
        setCart(JSON.parse(savedCart))
      } catch (e) {
        console.error('Failed to parse cart from localStorage')
      }
    }
    const savedCustomer = localStorage.getItem('homefood_customer')
    if (savedCustomer) {
      try {
        setCustomerInfo(JSON.parse(savedCustomer))
      } catch (e) {
        console.error('Failed to parse customer from localStorage')
      }
    }
  }, [])

  useEffect(() => {
    localStorage.setItem('homefood_cart', JSON.stringify(cart))
  }, [cart])

  useEffect(() => {
    localStorage.setItem('homefood_customer', JSON.stringify(customerInfo))
  }, [customerInfo])

  const loadSettings = async () => {
    try {
      const { data, error } = await supabase
        .from('settings')
        .select('setting_key, setting_value')

      if (!error && data) {
        const settingsMap = {}
        data.forEach(item => {
          settingsMap[item.setting_key] = item.setting_value
        })
        setSettings(settingsMap)
      }
    } catch (err) {
      console.error('Error loading settings:', err)
    } finally {
      setLoading(false)
    }
  }

  const addToCart = useCallback((food, quantity = 1) => {
    setCart(prev => {
      const existingItem = prev.find(item => item.id === food.id)
      if (existingItem) {
        return prev.map(item =>
          item.id === food.id
            ? { ...item, quantity: item.quantity + quantity }
            : item
        )
      }
      return [...prev, {
        id: food.id,
        name: food.name,
        price: food.offer_price > 0 ? food.offer_price : food.price,
        original_price: food.price,
        quantity,
        image_url: food.image_url,
        food_type: food.food_type,
        preparation_time: food.preparation_time
      }]
    })
  }, [])

  const removeFromCart = useCallback((foodId) => {
    setCart(prev => prev.filter(item => item.id !== foodId))
  }, [])

  const updateCartQuantity = useCallback((foodId, quantity) => {
    if (quantity <= 0) {
      removeFromCart(foodId)
      return
    }
    setCart(prev => prev.map(item =>
      item.id === foodId ? { ...item, quantity } : item
    ))
  }, [removeFromCart])

  const clearCart = useCallback(() => {
    setCart([])
  }, [])

  const cartTotal = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0)
  const cartCount = cart.reduce((sum, item) => sum + item.quantity, 0)

  const value = {
    cart,
    cartTotal,
    cartCount,
    settings,
    customerInfo,
    loading,
    addToCart,
    removeFromCart,
    updateCartQuantity,
    clearCart,
    setCustomerInfo,
    loadSettings
  }

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>
}

export function useApp() {
  const context = useContext(AppContext)
  if (!context) {
    throw new Error('useApp must be used within an AppProvider')
  }
  return context
}

export default AppContext
