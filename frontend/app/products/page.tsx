'use client';

import { useEffect, useState, Suspense } from 'react';
import { useSearchParams } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import api from '@/lib/api';
import Navbar from '@/components/Navbar';
import ProductCard from '@/components/ProductCard';
import { useCartStore } from '@/store/cart-store';
import { useAuth } from '@/lib/auth-context';
import { Filter, X, ChevronDown, Loader2, Grid, List } from 'lucide-react';
import { cn } from '@/lib/utils';

interface Product {
  id: string;
  name: string;
  description: string;
  category: string;
  price: number;
  discount_price: number | null;
  images: string[];
  sizes: string[];
  stock_quantity: number;
  is_available: boolean;
}

function ProductsContent() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [showFilters, setShowFilters] = useState(false);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const searchParams = useSearchParams();
  const { addToCart } = useCartStore();
  const { isAuthenticated } = useAuth();

  const [filters, setFilters] = useState({
    category: searchParams.get('category') || '',
    minPrice: '',
    maxPrice: '',
    search: searchParams.get('search') || '',
    sortBy: 'newest',
  });

  const categories = ['All', 'Men', 'Women', 'Shoes'];
  const priceRanges = [
    { label: 'All Prices', min: '', max: '' },
    { label: 'Under $50', min: '', max: '50' },
    { label: '$50 - $100', min: '50', max: '100' },
    { label: '$100 - $200', min: '100', max: '200' },
    { label: 'Over $200', min: '200', max: '' },
  ];

  useEffect(() => {
    fetchProducts();
  }, [filters]);

  const fetchProducts = async () => {
    setLoading(true);
    try {
      const params: any = {};
      if (filters.category && filters.category !== 'All') params.category = filters.category;
      if (filters.minPrice) params.min_price = filters.minPrice;
      if (filters.maxPrice) params.max_price = filters.maxPrice;
      if (filters.search) params.search = filters.search;

      const queryString = new URLSearchParams(params).toString();
      const response = await api.get(`/api/products/${queryString ? '?' + queryString : ''}`);
      let productsData = response.data;

      // Sort products
      if (filters.sortBy === 'price_low') {
        productsData.sort((a: Product, b: Product) => a.price - b.price);
      } else if (filters.sortBy === 'price_high') {
        productsData.sort((a: Product, b: Product) => b.price - a.price);
      }

      setProducts(productsData);
    } catch (error) {
      console.error('Error fetching products:', error);
      setProducts([]);
    } finally {
      setLoading(false);
    }
  };

  const handleCategoryChange = (category: string) => {
    setFilters({ ...filters, category: category === 'All' ? '' : category });
  };

  const handlePriceRangeChange = (min: string, max: string) => {
    setFilters({ ...filters, minPrice: min, maxPrice: max });
  };

  const clearFilters = () => {
    setFilters({
      category: '',
      minPrice: '',
      maxPrice: '',
      search: '',
      sortBy: 'newest',
    });
  };

  const handleAddToCart = async (productId: string) => {
    if (!isAuthenticated) {
      alert('Please login to add items to cart');
      return;
    }
    const product = products.find(p => p.id === productId);
    if (!product) return;

    try {
      await addToCart(productId, 1, product.sizes[0]);
      alert('Added to cart!');
    } catch (error) {
      alert('Failed to add to cart');
    }
  };

  const activeFiltersCount = [
    filters.category,
    filters.minPrice || filters.maxPrice,
    filters.search,
  ].filter(Boolean).length;

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.05,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.3 },
    },
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="pt-32 md:pt-40 pb-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          {/* Header */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8"
          >
            <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
              {filters.category ? `${filters.category}'s Collection` : 'All Products'}
            </h1>
            <p className="text-xl text-gray-600">
              {loading ? 'Loading...' : `${products.length} products found`}
            </p>
          </motion.div>

          {/* Filters Bar */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-white rounded-2xl shadow-lg p-6 mb-8"
          >
            <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
              {/* Mobile Filter Toggle */}
              <button
                onClick={() => setShowFilters(!showFilters)}
                className="lg:hidden flex items-center justify-center space-x-2 px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl font-semibold"
              >
                <Filter className="w-5 h-5" />
                <span>Filters</span>
                {activeFiltersCount > 0 && (
                  <span className="bg-white text-blue-600 px-2 py-0.5 rounded-full text-sm font-bold">
                    {activeFiltersCount}
                  </span>
                )}
              </button>

              {/* Desktop Filters */}
              <div className="hidden lg:flex items-center space-x-4 flex-1">
                {/* Category Filter */}
                <div className="flex items-center space-x-2 overflow-x-auto pb-2 lg:pb-0">
                  {categories.map((category) => (
                    <motion.button
                      key={category}
                      whileHover={{ scale: 1.05 }}
                      whileTap={{ scale: 0.95 }}
                      onClick={() => handleCategoryChange(category)}
                      className={cn(
                        'px-6 py-2.5 rounded-xl font-semibold whitespace-nowrap transition-all',
                        (filters.category === category || (category === 'All' && !filters.category))
                          ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      )}
                    >
                      {category}
                    </motion.button>
                  ))}
                </div>

                {/* Price Range Dropdown */}
                <div className="relative group">
                  <button className="flex items-center space-x-2 px-6 py-2.5 bg-gray-100 text-gray-700 rounded-xl font-semibold hover:bg-gray-200 transition-all">
                    <span>Price</span>
                    <ChevronDown className="w-4 h-4" />
                  </button>
                  <div className="absolute top-full mt-2 right-0 w-48 bg-white rounded-xl shadow-2xl border border-gray-100 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all z-50">
                    {priceRanges.map((range) => (
                      <button
                        key={range.label}
                        onClick={() => handlePriceRangeChange(range.min, range.max)}
                        className={cn(
                          'block w-full text-left px-4 py-3 hover:bg-blue-50 hover:text-blue-600 transition-all first:rounded-t-xl last:rounded-b-xl',
                          filters.minPrice === range.min && filters.maxPrice === range.max && 'bg-blue-50 text-blue-600 font-semibold'
                        )}
                      >
                        {range.label}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Clear Filters */}
                {activeFiltersCount > 0 && (
                  <motion.button
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={clearFilters}
                    className="flex items-center space-x-2 px-4 py-2.5 text-red-600 hover:bg-red-50 rounded-xl font-semibold transition-all"
                  >
                    <X className="w-4 h-4" />
                    <span>Clear</span>
                  </motion.button>
                )}
              </div>

              {/* Sort By & View Mode */}
              <div className="flex items-center space-x-3">
                <span className="text-gray-600 font-medium hidden md:inline">Sort:</span>
                <select
                  value={filters.sortBy}
                  onChange={(e) => setFilters({ ...filters, sortBy: e.target.value })}
                  className="px-4 py-2.5 bg-gray-100 text-gray-700 rounded-xl font-semibold focus:outline-none focus:ring-2 focus:ring-blue-600 transition-all"
                >
                  <option value="newest">Newest</option>
                  <option value="price_low">Price: Low to High</option>
                  <option value="price_high">Price: High to Low</option>
                </select>

                {/* View Mode Toggle */}
                <div className="hidden md:flex items-center space-x-1 bg-gray-100 rounded-xl p-1">
                  <button
                    onClick={() => setViewMode('grid')}
                    className={cn(
                      'p-2 rounded-lg transition-all',
                      viewMode === 'grid' ? 'bg-white shadow-md' : 'hover:bg-gray-200'
                    )}
                  >
                    <Grid className="w-5 h-5" />
                  </button>
                  <button
                    onClick={() => setViewMode('list')}
                    className={cn(
                      'p-2 rounded-lg transition-all',
                      viewMode === 'list' ? 'bg-white shadow-md' : 'hover:bg-gray-200'
                    )}
                  >
                    <List className="w-5 h-5" />
                  </button>
                </div>
              </div>
            </div>

            {/* Mobile Filters Panel */}
            <AnimatePresence>
              {showFilters && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  className="lg:hidden mt-6 pt-6 border-t border-gray-200 space-y-4"
                >
                  {/* Categories */}
                  <div>
                    <h3 className="font-bold text-gray-900 mb-3">Categories</h3>
                    <div className="flex flex-wrap gap-2">
                      {categories.map((category) => (
                        <button
                          key={category}
                          onClick={() => handleCategoryChange(category)}
                          className={cn(
                            'px-4 py-2 rounded-xl font-semibold transition-all',
                            (filters.category === category || (category === 'All' && !filters.category))
                              ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white'
                              : 'bg-gray-100 text-gray-700'
                          )}
                        >
                          {category}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Price Ranges */}
                  <div>
                    <h3 className="font-bold text-gray-900 mb-3">Price Range</h3>
                    <div className="space-y-2">
                      {priceRanges.map((range) => (
                        <button
                          key={range.label}
                          onClick={() => handlePriceRangeChange(range.min, range.max)}
                          className={cn(
                            'block w-full text-left px-4 py-3 rounded-xl font-semibold transition-all',
                            filters.minPrice === range.min && filters.maxPrice === range.max
                              ? 'bg-blue-50 text-blue-600'
                              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                          )}
                        >
                          {range.label}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Clear Filters */}
                  {activeFiltersCount > 0 && (
                    <button
                      onClick={clearFilters}
                      className="w-full flex items-center justify-center space-x-2 px-4 py-3 text-red-600 bg-red-50 rounded-xl font-semibold hover:bg-red-100 transition-all"
                    >
                      <X className="w-5 h-5" />
                      <span>Clear All Filters</span>
                    </button>
                  )}
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>

          {/* Products Grid */}
          {loading ? (
            <div className="flex items-center justify-center py-20">
              <Loader2 className="w-12 h-12 text-blue-600 animate-spin" />
            </div>
          ) : products.length > 0 ? (
            <motion.div
              variants={containerVariants}
              initial="hidden"
              animate="visible"
              className={cn(
                'grid gap-6',
                viewMode === 'grid'
                  ? 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4'
                  : 'grid-cols-1'
              )}
            >
              {products.map((product, index) => (
                <motion.div key={product.id} variants={itemVariants}>
                  <ProductCard
                    id={product.id}
                    name={product.name}
                    price={product.discount_price || product.price}
                    image={product.images?.[0] || '📦'}
                    category={product.category}
                    rating={4.5}
                    discount={product.discount_price ? Math.round(((product.price - product.discount_price) / product.price) * 100) : undefined}
                    onAddToCart={() => handleAddToCart(product.id)}
                  />
                </motion.div>
              ))}
            </motion.div>
          ) : (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-center py-20"
            >
              <div className="text-8xl mb-6">🔍</div>
              <h3 className="text-2xl font-bold text-gray-900 mb-2">No products found</h3>
              <p className="text-gray-600 mb-6">Try adjusting your filters or search terms</p>
              <button
                onClick={clearFilters}
                className="px-8 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl font-semibold hover:shadow-lg transition-all"
              >
                Clear Filters
              </button>
            </motion.div>
          )}
        </div>
      </main>
    </div>
  );
}

// Main component with Suspense boundary
export default function ProductsPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex items-center justify-center pt-40">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin" />
        </div>
      </div>
    }>
      <ProductsContent />
    </Suspense>
  );
}
