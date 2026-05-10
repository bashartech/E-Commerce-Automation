'use client';

import { motion } from 'framer-motion';
import Link from 'next/link';
import Navbar from '@/components/Navbar';
import HeroCarousel from '@/components/HeroCarousel';
import ProductCard from '@/components/ProductCard';
import {
  ShoppingBag,
  Truck,
  Shield,
  Headphones,
  Star,
  TrendingUp,
  Award,
  Clock,
  Zap,
  Heart,
  Package,
  Shirt,
  ChevronRight,
  Mail,
} from 'lucide-react';
import { useState, useEffect } from 'react';

export default function Home() {
  const [timeLeft, setTimeLeft] = useState({
    hours: 23,
    minutes: 59,
    seconds: 59,
  });

  useEffect(() => {
    const timer = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev.seconds > 0) {
          return { ...prev, seconds: prev.seconds - 1 };
        } else if (prev.minutes > 0) {
          return { ...prev, minutes: prev.minutes - 1, seconds: 59 };
        } else if (prev.hours > 0) {
          return { hours: prev.hours - 1, minutes: 59, seconds: 59 };
        }
        return prev;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  const categories = [
    { name: "Men's Fashion", icon: '👔', href: '/products?category=Men', gradient: 'from-blue-500 to-blue-700' },
    { name: "Women's Fashion", icon: '👗', href: '/products?category=Women', gradient: 'from-pink-500 to-purple-700' },
    { name: 'Shoes', icon: '👟', href: '/products?category=Shoes', gradient: 'from-orange-500 to-red-700' },
    { name: 'Accessories', icon: '👜', href: '/products?category=Accessories', gradient: 'from-green-500 to-teal-700' },
    { name: 'Electronics', icon: '📱', href: '/products?category=Electronics', gradient: 'from-indigo-500 to-purple-700' },
    { name: 'Home & Living', icon: '🏠', href: '/products?category=Home', gradient: 'from-yellow-500 to-orange-700' },
  ];

  const flashDeals = [
    { id: '1', name: "Men's Classic T-Shirt", price: 29.99, image: '👕', category: 'Men', rating: 4.5, discount: 40 },
    { id: '2', name: "Women's Summer Dress", price: 89.99, image: '👗', category: 'Women', rating: 4.8, discount: 35 },
    { id: '3', name: 'Running Sneakers', price: 129.99, image: '👟', category: 'Shoes', rating: 4.7, discount: 30 },
    { id: '4', name: 'Leather Boots', price: 149.99, image: '🥾', category: 'Shoes', rating: 4.6, discount: 25 },
  ];

  const featuredProducts = [
    { id: '5', name: "Men's Slim Fit Jeans", price: 79.99, image: '👖', category: 'Men', rating: 4.5 },
    { id: '6', name: "Women's Casual Blouse", price: 49.99, image: '👚', category: 'Women', rating: 4.7 },
    { id: '7', name: 'Canvas Shoes', price: 59.99, image: '👞', category: 'Shoes', rating: 4.4 },
    { id: '8', name: 'High-Top Sneakers', price: 99.99, image: '👟', category: 'Shoes', rating: 4.8 },
  ];

  const testimonials = [
    { name: 'Sarah Johnson', rating: 5, text: 'Amazing quality and fast shipping! Will definitely order again.', avatar: '👩' },
    { name: 'Michael Chen', rating: 5, text: 'Best online shopping experience. Great customer service!', avatar: '👨' },
    { name: 'Emily Davis', rating: 5, text: 'Love the variety of products. Everything arrived in perfect condition.', avatar: '👩‍🦰' },
  ];

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.5 },
    },
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="pt-32 md:pt-40">
        {/* Hero Section */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mb-16">
          <HeroCarousel />
        </section>

        {/* Categories Section */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mb-20">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5 }}
            className="text-center mb-12"
          >
            <h2 className="text-4xl font-bold text-gray-900 mb-4">Shop by Category</h2>
            <p className="text-xl text-gray-600">Explore our curated collections</p>
          </motion.div>

          <motion.div
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4"
          >
            {categories.map((category, index) => (
              <motion.div key={category.name} variants={itemVariants}>
                <Link href={category.href}>
                  <motion.div
                    whileHover={{ scale: 1.05, y: -5 }}
                    whileTap={{ scale: 0.95 }}
                    className={`bg-gradient-to-br ${category.gradient} rounded-2xl p-6 text-center text-white shadow-lg hover:shadow-2xl transition-all cursor-pointer`}
                  >
                    <div className="text-5xl mb-3">{category.icon}</div>
                    <h3 className="font-bold text-sm">{category.name}</h3>
                  </motion.div>
                </Link>
              </motion.div>
            ))}
          </motion.div>
        </section>

        {/* Flash Deals Section */}
        <section className="bg-gradient-to-r from-red-500 via-pink-500 to-purple-600 py-16 mb-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="flex flex-col md:flex-row items-center justify-between mb-8"
            >
              <div className="text-white mb-6 md:mb-0">
                <div className="flex items-center space-x-3 mb-2">
                  <Zap className="w-8 h-8" />
                  <h2 className="text-4xl font-bold">Flash Deals</h2>
                </div>
                <p className="text-white/90 text-lg">Limited time offers - Grab them fast!</p>
              </div>

              {/* Countdown Timer */}
              <div className="flex items-center space-x-4">
                <div className="text-center bg-white/20 backdrop-blur-md rounded-xl p-4 min-w-[80px]">
                  <div className="text-3xl font-bold text-white">{String(timeLeft.hours).padStart(2, '0')}</div>
                  <div className="text-xs text-white/80 uppercase">Hours</div>
                </div>
                <div className="text-3xl font-bold text-white">:</div>
                <div className="text-center bg-white/20 backdrop-blur-md rounded-xl p-4 min-w-[80px]">
                  <div className="text-3xl font-bold text-white">{String(timeLeft.minutes).padStart(2, '0')}</div>
                  <div className="text-xs text-white/80 uppercase">Minutes</div>
                </div>
                <div className="text-3xl font-bold text-white">:</div>
                <div className="text-center bg-white/20 backdrop-blur-md rounded-xl p-4 min-w-[80px]">
                  <div className="text-3xl font-bold text-white">{String(timeLeft.seconds).padStart(2, '0')}</div>
                  <div className="text-xs text-white/80 uppercase">Seconds</div>
                </div>
              </div>
            </motion.div>

            <motion.div
              variants={containerVariants}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6"
            >
              {flashDeals.map((product) => (
                <motion.div key={product.id} variants={itemVariants}>
                  <ProductCard {...product} />
                </motion.div>
              ))}
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.3 }}
              className="text-center mt-8"
            >
              <Link
                href="/products?deals=true"
                className="inline-flex items-center space-x-2 bg-white text-purple-600 px-8 py-4 rounded-xl font-bold text-lg hover:bg-gray-100 transform hover:scale-105 transition-all shadow-2xl"
              >
                <span>View All Deals</span>
                <ChevronRight className="w-5 h-5" />
              </Link>
            </motion.div>
          </div>
        </section>

        {/* Features Section */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mb-20">
          <motion.div
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            className="grid grid-cols-1 md:grid-cols-4 gap-8"
          >
            {[
              { icon: Truck, title: 'Free Shipping', desc: 'On orders over $50', color: 'blue' },
              { icon: Shield, title: 'Secure Payment', desc: '100% secure transactions', color: 'green' },
              { icon: Headphones, title: '24/7 Support', desc: 'Dedicated customer service', color: 'purple' },
              { icon: Award, title: 'Best Quality', desc: 'Premium products guaranteed', color: 'yellow' },
            ].map((feature, index) => {
              const Icon = feature.icon;
              return (
                <motion.div
                  key={feature.title}
                  variants={itemVariants}
                  whileHover={{ y: -5 }}
                  className="text-center group"
                >
                  <motion.div
                    whileHover={{ rotate: 360 }}
                    transition={{ duration: 0.5 }}
                    className={`inline-flex items-center justify-center w-20 h-20 bg-${feature.color}-100 text-${feature.color}-600 rounded-2xl mb-4 group-hover:bg-${feature.color}-600 group-hover:text-white transition-all shadow-lg`}
                  >
                    <Icon className="w-10 h-10" />
                  </motion.div>
                  <h3 className="text-xl font-bold text-gray-900 mb-2">{feature.title}</h3>
                  <p className="text-gray-600">{feature.desc}</p>
                </motion.div>
              );
            })}
          </motion.div>
        </section>

        {/* Featured Products / Best Sellers */}
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mb-20">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-12"
          >
            <div className="flex items-center justify-center space-x-3 mb-4">
              <Star className="w-8 h-8 text-yellow-500 fill-yellow-500" />
              <h2 className="text-4xl font-bold text-gray-900">Best Sellers</h2>
              <Star className="w-8 h-8 text-yellow-500 fill-yellow-500" />
            </div>
            <p className="text-xl text-gray-600">Our most popular products loved by customers</p>
          </motion.div>

          <motion.div
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
            className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6"
          >
            {featuredProducts.map((product) => (
              <motion.div key={product.id} variants={itemVariants}>
                <ProductCard {...product} />
              </motion.div>
            ))}
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: 0.3 }}
            className="text-center mt-12"
          >
            <Link
              href="/products"
              className="inline-flex items-center space-x-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white px-8 py-4 rounded-xl font-bold text-lg hover:shadow-2xl transform hover:scale-105 transition-all"
            >
              <span>View All Products</span>
              <ChevronRight className="w-5 h-5" />
            </Link>
          </motion.div>
        </section>

        {/* Testimonials Section */}
        <section className="bg-white py-20 mb-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="text-center mb-12"
            >
              <h2 className="text-4xl font-bold text-gray-900 mb-4">What Our Customers Say</h2>
              <p className="text-xl text-gray-600">Real reviews from real people</p>
            </motion.div>

            <motion.div
              variants={containerVariants}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              className="grid grid-cols-1 md:grid-cols-3 gap-8"
            >
              {testimonials.map((testimonial, index) => (
                <motion.div
                  key={testimonial.name}
                  variants={itemVariants}
                  whileHover={{ y: -5, scale: 1.02 }}
                  className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-2xl p-8 shadow-lg hover:shadow-2xl transition-all"
                >
                  <div className="flex items-center space-x-4 mb-4">
                    <div className="text-5xl">{testimonial.avatar}</div>
                    <div>
                      <h4 className="font-bold text-gray-900">{testimonial.name}</h4>
                      <div className="flex items-center">
                        {[...Array(testimonial.rating)].map((_, i) => (
                          <Star key={i} className="w-4 h-4 text-yellow-400 fill-yellow-400" />
                        ))}
                      </div>
                    </div>
                  </div>
                  <p className="text-gray-700 leading-relaxed italic">"{testimonial.text}"</p>
                </motion.div>
              ))}
            </motion.div>
          </div>
        </section>

        {/* Newsletter Section */}
        <section className="bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 py-20 mb-20">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
            >
              <div className="flex items-center justify-center mb-6">
                <motion.div
                  animate={{ rotate: [0, 10, -10, 0] }}
                  transition={{ repeat: Infinity, duration: 2 }}
                >
                  <Mail className="w-16 h-16 text-white" />
                </motion.div>
              </div>
              <h2 className="text-4xl md:text-5xl font-bold text-white mb-4">
                Subscribe to Our Newsletter
              </h2>
              <p className="text-xl text-white/90 mb-8">
                Get exclusive deals, new arrivals, and special offers delivered to your inbox!
              </p>
              <form className="flex flex-col sm:flex-row gap-4 max-w-xl mx-auto">
                <input
                  type="email"
                  placeholder="Enter your email address"
                  className="flex-1 px-6 py-4 rounded-xl border-2 border-white/20 bg-white/10 backdrop-blur-md text-white placeholder-white/60 focus:outline-none focus:border-white transition-all"
                />
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  type="submit"
                  className="px-8 py-4 bg-white text-purple-600 rounded-xl font-bold text-lg hover:bg-gray-100 transition-all shadow-2xl"
                >
                  Subscribe
                </motion.button>
              </form>
            </motion.div>
          </div>
        </section>

        {/* Footer */}
        <footer className="bg-gray-900 text-white py-16">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-12 mb-12">
              <div>
                <div className="flex items-center space-x-2 mb-6">
                  <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-2.5 rounded-xl">
                    <ShoppingBag className="w-7 h-7" />
                  </div>
                  <span className="text-2xl font-bold">ShopHub</span>
                </div>
                <p className="text-gray-400 leading-relaxed">
                  Your trusted online shopping destination for quality products and exceptional service.
                </p>
              </div>
              <div>
                <h4 className="font-bold text-lg mb-4">Quick Links</h4>
                <ul className="space-y-3 text-gray-400">
                  <li><Link href="/products" className="hover:text-white transition-colors">All Products</Link></li>
                  <li><Link href="/products?category=Men" className="hover:text-white transition-colors">Men Collection</Link></li>
                  <li><Link href="/products?category=Women" className="hover:text-white transition-colors">Women Collection</Link></li>
                  <li><Link href="/products?category=Shoes" className="hover:text-white transition-colors">Shoes</Link></li>
                </ul>
              </div>
              <div>
                <h4 className="font-bold text-lg mb-4">Customer Service</h4>
                <ul className="space-y-3 text-gray-400">
                  <li><Link href="/about" className="hover:text-white transition-colors">About Us</Link></li>
                  <li><a href="mailto:support@shophub.com" className="hover:text-white transition-colors">Contact</a></li>
                  <li><a href="#" className="hover:text-white transition-colors">Shipping Info</a></li>
                  <li><a href="#" className="hover:text-white transition-colors">Returns</a></li>
                </ul>
              </div>
              <div>
                <h4 className="font-bold text-lg mb-4">Contact Info</h4>
                <ul className="space-y-3 text-gray-400">
                  <li>📧 support@shophub.com</li>
                  <li>📞 +1 (555) 123-4567</li>
                  <li>📍 123 Shopping St, NY 10001</li>
                </ul>
              </div>
            </div>
            <div className="border-t border-gray-800 pt-8 text-center text-gray-400">
              <p>&copy; 2026 ShopHub. All rights reserved. Built with ❤️ using Next.js & FastAPI</p>
            </div>
          </div>
        </footer>
      </main>
    </div>
  );
}
