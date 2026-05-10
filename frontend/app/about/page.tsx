'use client';

import { motion } from 'framer-motion';
import Navbar from '@/components/Navbar';
import { ShoppingBag, Target, Users, Award, Heart, Zap, Globe, TrendingUp, Mail, Phone, MapPin } from 'lucide-react';

export default function About() {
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

      <main className="pt-24 md:pt-32">
        {/* Hero Section */}
        <section className="bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 text-white py-20 relative overflow-hidden">
          <div className="absolute inset-0 bg-black opacity-10"></div>
          <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="text-center"
            >
              <motion.div
                animate={{ rotate: [0, 10, -10, 0] }}
                transition={{ repeat: Infinity, duration: 3, repeatDelay: 2 }}
                className="inline-block mb-6"
              >
                <div className="bg-white/20 backdrop-blur-md p-6 rounded-3xl">
                  <ShoppingBag className="w-16 h-16 text-white" />
                </div>
              </motion.div>
              <h1 className="text-5xl md:text-6xl font-bold mb-6">About ShopHub</h1>
              <p className="text-xl text-white/90 max-w-3xl mx-auto leading-relaxed">
                Your trusted online shopping destination, delivering quality products and exceptional service since 2020.
              </p>
            </motion.div>
          </div>
        </section>

        {/* Our Story */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
              <motion.div
                initial={{ opacity: 0, x: -50 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.6 }}
              >
                <h2 className="text-4xl font-bold text-gray-900 mb-6">Our Story</h2>
                <div className="space-y-4 text-gray-700 leading-relaxed">
                  <p>
                    ShopHub was founded with a simple mission: to make online shopping accessible,
                    enjoyable, and trustworthy for everyone. What started as a small team with big
                    dreams has grown into a thriving e-commerce platform serving thousands of
                    satisfied customers worldwide.
                  </p>
                  <p>
                    We believe that shopping should be more than just a transaction. It's about
                    discovering products you love, getting great value, and enjoying a seamless
                    experience from browsing to delivery.
                  </p>
                  <p>
                    Today, we partner with trusted brands and suppliers to bring you a curated
                    selection of fashion, footwear, and accessories that combine quality, style,
                    and affordability.
                  </p>
                </div>
              </motion.div>
              <motion.div
                initial={{ opacity: 0, x: 50 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.6 }}
                className="bg-gradient-to-br from-blue-100 to-purple-100 rounded-3xl p-12 text-center"
              >
                <div className="space-y-8">
                  {[
                    { value: '10,000+', label: 'Happy Customers', color: 'text-blue-600' },
                    { value: '500+', label: 'Quality Products', color: 'text-purple-600' },
                    { value: '4.9★', label: 'Average Rating', color: 'text-pink-600' },
                  ].map((stat, index) => (
                    <motion.div
                      key={stat.label}
                      initial={{ opacity: 0, scale: 0.5 }}
                      whileInView={{ opacity: 1, scale: 1 }}
                      viewport={{ once: true }}
                      transition={{ delay: index * 0.2, type: 'spring' }}
                    >
                      <div className={`text-5xl font-bold ${stat.color} mb-2`}>{stat.value}</div>
                      <div className="text-gray-700 font-semibold">{stat.label}</div>
                    </motion.div>
                  ))}
                </div>
              </motion.div>
            </div>
          </div>
        </section>

        {/* Our Values */}
        <section className="py-20 bg-gray-50">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              className="text-center mb-12"
            >
              <h2 className="text-4xl font-bold text-gray-900 mb-4">Our Values</h2>
              <p className="text-xl text-gray-600">The principles that guide everything we do</p>
            </motion.div>
            <motion.div
              variants={containerVariants}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8"
            >
              {[
                { icon: Heart, title: 'Customer First', desc: 'Your satisfaction is our top priority. We go above and beyond to ensure you have the best experience.', color: 'blue' },
                { icon: Award, title: 'Quality Assured', desc: 'Every product is carefully vetted to meet our high standards for quality and durability.', color: 'green' },
                { icon: Zap, title: 'Innovation', desc: 'We leverage the latest technology to provide you with a seamless shopping experience.', color: 'purple' },
                { icon: Globe, title: 'Sustainability', desc: "We're committed to responsible practices that protect our planet for future generations.", color: 'orange' },
              ].map((value) => {
                const Icon = value.icon;
                return (
                  <motion.div
                    key={value.title}
                    variants={itemVariants}
                    whileHover={{ y: -10, scale: 1.02 }}
                    className="bg-white rounded-2xl p-8 text-center shadow-lg hover:shadow-2xl transition-all"
                  >
                    <motion.div
                      whileHover={{ rotate: 360 }}
                      transition={{ duration: 0.5 }}
                      className={`bg-${value.color}-100 text-${value.color}-600 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6`}
                    >
                      <Icon className="w-8 h-8" />
                    </motion.div>
                    <h3 className="text-xl font-bold text-gray-900 mb-3">{value.title}</h3>
                    <p className="text-gray-600">{value.desc}</p>
                  </motion.div>
                );
              })}
            </motion.div>
          </div>
        </section>

        {/* Our Mission */}
        <section className="py-20 bg-white">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              variants={containerVariants}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
              className="grid grid-cols-1 md:grid-cols-3 gap-8"
            >
              {[
                { icon: Target, title: 'Our Mission', desc: 'To revolutionize online shopping by combining cutting-edge technology with personalized service, making it easy for everyone to find and purchase products they love.', gradient: 'from-blue-50 to-blue-100', iconBg: 'bg-blue-600' },
                { icon: Users, title: 'Our Team', desc: 'A diverse group of passionate individuals dedicated to creating the best shopping experience. From tech experts to customer service heroes, we\'re here for you.', gradient: 'from-purple-50 to-purple-100', iconBg: 'bg-purple-600' },
                { icon: TrendingUp, title: 'Our Vision', desc: 'To become the world\'s most trusted and innovative e-commerce platform, where customers discover amazing products and brands thrive.', gradient: 'from-pink-50 to-pink-100', iconBg: 'bg-pink-600' },
              ].map((item) => {
                const Icon = item.icon;
                return (
                  <motion.div
                    key={item.title}
                    variants={itemVariants}
                    whileHover={{ y: -5, scale: 1.02 }}
                    className={`bg-gradient-to-br ${item.gradient} rounded-2xl p-8 shadow-lg hover:shadow-2xl transition-all`}
                  >
                    <motion.div
                      whileHover={{ rotate: 360 }}
                      transition={{ duration: 0.5 }}
                      className={`${item.iconBg} text-white w-14 h-14 rounded-xl flex items-center justify-center mb-6`}
                    >
                      <Icon className="w-7 h-7" />
                    </motion.div>
                    <h3 className="text-2xl font-bold text-gray-900 mb-4">{item.title}</h3>
                    <p className="text-gray-700 leading-relaxed">{item.desc}</p>
                  </motion.div>
                );
              })}
            </motion.div>
          </div>
        </section>

        {/* Contact CTA */}
        <section className="py-20 bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 text-white relative overflow-hidden">
          <div className="absolute inset-0 bg-black opacity-10"></div>
          <div className="relative max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
            <motion.div
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.6 }}
            >
              <motion.div
                animate={{ scale: [1, 1.1, 1] }}
                transition={{ repeat: Infinity, duration: 2, repeatDelay: 1 }}
                className="inline-block mb-6"
              >
                <Mail className="w-16 h-16 text-white" />
              </motion.div>
              <h2 className="text-4xl md:text-5xl font-bold mb-6">
                Have Questions?
              </h2>
              <p className="text-xl text-white/90 mb-8">
                Our customer support team is here to help you 24/7. Reach out anytime!
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center mb-8">
                <motion.a
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  href="mailto:support@shophub.com"
                  className="inline-flex items-center justify-center px-8 py-4 bg-white text-blue-600 rounded-xl font-bold text-lg hover:bg-gray-100 transition shadow-2xl"
                >
                  <Mail className="w-5 h-5 mr-2" />
                  Email Us
                </motion.a>
                <motion.a
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  href="tel:+15551234567"
                  className="inline-flex items-center justify-center px-8 py-4 bg-transparent border-2 border-white text-white rounded-xl font-bold text-lg hover:bg-white hover:text-blue-600 transition"
                >
                  <Phone className="w-5 h-5 mr-2" />
                  Call Us
                </motion.a>
              </div>
              <div className="space-y-2 text-white/90">
                <p className="flex items-center justify-center space-x-2">
                  <Mail className="w-5 h-5" />
                  <span>support@shophub.com</span>
                </p>
                <p className="flex items-center justify-center space-x-2">
                  <Phone className="w-5 h-5" />
                  <span>+1 (555) 123-4567</span>
                </p>
                <p className="flex items-center justify-center space-x-2">
                  <MapPin className="w-5 h-5" />
                  <span>123 Shopping St, New York, NY 10001</span>
                </p>
              </div>
            </motion.div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
            <div>
              <div className="flex items-center space-x-2 mb-4">
                <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-2 rounded-lg">
                  <ShoppingBag className="w-6 h-6" />
                </div>
                <span className="text-xl font-bold">ShopHub</span>
              </div>
              <p className="text-gray-400 text-sm">
                Your trusted online shopping destination for quality products and exceptional service.
              </p>
            </div>
            <div>
              <h4 className="font-bold mb-4">Quick Links</h4>
              <ul className="space-y-2 text-gray-400 text-sm">
                <li><a href="/products" className="hover:text-white transition">All Products</a></li>
                <li><a href="/products?category=Men" className="hover:text-white transition">Men Collection</a></li>
                <li><a href="/products?category=Women" className="hover:text-white transition">Women Collection</a></li>
                <li><a href="/products?category=Shoes" className="hover:text-white transition">Shoes</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold mb-4">Customer Service</h4>
              <ul className="space-y-2 text-gray-400 text-sm">
                <li><a href="/about" className="hover:text-white transition">About Us</a></li>
                <li><a href="mailto:support@shophub.com" className="hover:text-white transition">Contact</a></li>
                <li><a href="#" className="hover:text-white transition">Shipping Info</a></li>
                <li><a href="#" className="hover:text-white transition">Returns</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-bold mb-4">Contact Info</h4>
              <ul className="space-y-2 text-gray-400 text-sm">
                <li className="flex items-center space-x-2">
                  <Mail className="w-4 h-4" />
                  <span>support@shophub.com</span>
                </li>
                <li className="flex items-center space-x-2">
                  <Phone className="w-4 h-4" />
                  <span>+1 (555) 123-4567</span>
                </li>
                <li className="flex items-center space-x-2">
                  <MapPin className="w-4 h-4" />
                  <span>123 Shopping St, NY 10001</span>
                </li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 pt-8 text-center text-gray-400 text-sm">
            <p>&copy; 2026 ShopHub. All rights reserved. Built with ❤️ using Next.js & FastAPI</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

// export default function About() {
//   return (
//     <div className="min-h-screen bg-gray-50">
//       <Navbar />

//       <main>
//         {/* Hero Section */}
//         <section className="bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 text-white py-20">
//           <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
//             <div className="text-center">
//               <h1 className="text-5xl md:text-6xl font-bold mb-6">About ShopHub</h1>
//               <p className="text-xl text-gray-100 max-w-3xl mx-auto">
//                 Your trusted online shopping destination, delivering quality products and exceptional service since 2020.
//               </p>
//             </div>
//           </div>
//         </section>

//         {/* Our Story */}
//         <section className="py-20 bg-white">
//           <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
//             <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
//               <div>
//                 <h2 className="text-4xl font-bold text-gray-900 mb-6">Our Story</h2>
//                 <div className="space-y-4 text-gray-700 leading-relaxed">
//                   <p>
//                     ShopHub was founded with a simple mission: to make online shopping accessible,
//                     enjoyable, and trustworthy for everyone. What started as a small team with big
//                     dreams has grown into a thriving e-commerce platform serving thousands of
//                     satisfied customers worldwide.
//                   </p>
//                   <p>
//                     We believe that shopping should be more than just a transaction. It's about
//                     discovering products you love, getting great value, and enjoying a seamless
//                     experience from browsing to delivery.
//                   </p>
//                   <p>
//                     Today, we partner with trusted brands and suppliers to bring you a curated
//                     selection of fashion, footwear, and accessories that combine quality, style,
//                     and affordability.
//                   </p>
//                 </div>
//               </div>
//               <div className="bg-gradient-to-br from-blue-100 to-purple-100 rounded-3xl p-12 text-center">
//                 <div className="space-y-8">
//                   <div>
//                     <div className="text-5xl font-bold text-blue-600 mb-2">10,000+</div>
//                     <div className="text-gray-700 font-semibold">Happy Customers</div>
//                   </div>
//                   <div>
//                     <div className="text-5xl font-bold text-purple-600 mb-2">500+</div>
//                     <div className="text-gray-700 font-semibold">Quality Products</div>
//                   </div>
//                   <div>
//                     <div className="text-5xl font-bold text-pink-600 mb-2">4.9★</div>
//                     <div className="text-gray-700 font-semibold">Average Rating</div>
//                   </div>
//                 </div>
//               </div>
//             </div>
//           </div>
//         </section>

//         {/* Our Values */}
//         <section className="py-20 bg-gray-50">
//           <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
//             <div className="text-center mb-12">
//               <h2 className="text-4xl font-bold text-gray-900 mb-4">Our Values</h2>
//               <p className="text-xl text-gray-600">The principles that guide everything we do</p>
//             </div>
//             <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
//               <div className="bg-white rounded-2xl p-8 text-center hover:shadow-xl transition">
//                 <div className="bg-blue-100 text-blue-600 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6">
//                   <Heart className="w-8 h-8" />
//                 </div>
//                 <h3 className="text-xl font-bold text-gray-900 mb-3">Customer First</h3>
//                 <p className="text-gray-600">
//                   Your satisfaction is our top priority. We go above and beyond to ensure you have the best experience.
//                 </p>
//               </div>
//               <div className="bg-white rounded-2xl p-8 text-center hover:shadow-xl transition">
//                 <div className="bg-green-100 text-green-600 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6">
//                   <Award className="w-8 h-8" />
//                 </div>
//                 <h3 className="text-xl font-bold text-gray-900 mb-3">Quality Assured</h3>
//                 <p className="text-gray-600">
//                   Every product is carefully vetted to meet our high standards for quality and durability.
//                 </p>
//               </div>
//               <div className="bg-white rounded-2xl p-8 text-center hover:shadow-xl transition">
//                 <div className="bg-purple-100 text-purple-600 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6">
//                   <Zap className="w-8 h-8" />
//                 </div>
//                 <h3 className="text-xl font-bold text-gray-900 mb-3">Innovation</h3>
//                 <p className="text-gray-600">
//                   We leverage the latest technology to provide you with a seamless shopping experience.
//                 </p>
//               </div>
//               <div className="bg-white rounded-2xl p-8 text-center hover:shadow-xl transition">
//                 <div className="bg-orange-100 text-orange-600 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6">
//                   <Globe className="w-8 h-8" />
//                 </div>
//                 <h3 className="text-xl font-bold text-gray-900 mb-3">Sustainability</h3>
//                 <p className="text-gray-600">
//                   We're committed to responsible practices that protect our planet for future generations.
//                 </p>
//               </div>
//             </div>
//           </div>
//         </section>

//         {/* Our Mission */}
//         <section className="py-20 bg-white">
//           <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
//             <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
//               <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-2xl p-8">
//                 <div className="bg-blue-600 text-white w-14 h-14 rounded-xl flex items-center justify-center mb-6">
//                   <Target className="w-7 h-7" />
//                 </div>
//                 <h3 className="text-2xl font-bold text-gray-900 mb-4">Our Mission</h3>
//                 <p className="text-gray-700 leading-relaxed">
//                   To revolutionize online shopping by combining cutting-edge technology with
//                   personalized service, making it easy for everyone to find and purchase products they love.
//                 </p>
//               </div>
//               <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-2xl p-8">
//                 <div className="bg-purple-600 text-white w-14 h-14 rounded-xl flex items-center justify-center mb-6">
//                   <Users className="w-7 h-7" />
//                 </div>
//                 <h3 className="text-2xl font-bold text-gray-900 mb-4">Our Team</h3>
//                 <p className="text-gray-700 leading-relaxed">
//                   A diverse group of passionate individuals dedicated to creating the best shopping
//                   experience. From tech experts to customer service heroes, we're here for you.
//                 </p>
//               </div>
//               <div className="bg-gradient-to-br from-pink-50 to-pink-100 rounded-2xl p-8">
//                 <div className="bg-pink-600 text-white w-14 h-14 rounded-xl flex items-center justify-center mb-6">
//                   <TrendingUp className="w-7 h-7" />
//                 </div>
//                 <h3 className="text-2xl font-bold text-gray-900 mb-4">Our Vision</h3>
//                 <p className="text-gray-700 leading-relaxed">
//                   To become the world's most trusted and innovative e-commerce platform, where
//                   customers discover amazing products and brands thrive.
//                 </p>
//               </div>
//             </div>
//           </div>
//         </section>

//         {/* Contact CTA */}
//         <section className="py-20 bg-gradient-to-r from-blue-600 to-purple-600 text-white">
//           <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
//             <h2 className="text-4xl md:text-5xl font-bold mb-6">
//               Have Questions?
//             </h2>
//             <p className="text-xl text-gray-100 mb-8">
//               Our customer support team is here to help you 24/7. Reach out anytime!
//             </p>
//             <div className="flex flex-col sm:flex-row gap-4 justify-center">
//               <a
//                 href="mailto:support@shophub.com"
//                 className="inline-flex items-center justify-center px-8 py-4 bg-white text-blue-600 rounded-lg font-bold text-lg hover:bg-gray-100 transform hover:scale-105 transition shadow-xl"
//               >
//                 Email Us
//               </a>
//               <a
//                 href="tel:+15551234567"
//                 className="inline-flex items-center justify-center px-8 py-4 bg-transparent border-2 border-white text-white rounded-lg font-bold text-lg hover:bg-white hover:text-blue-600 transition"
//               >
//                 Call Us
//               </a>
//             </div>
//             <div className="mt-8 text-gray-200">
//               <p>📧 support@shophub.com</p>
//               <p>📞 +1 (555) 123-4567</p>
//               <p>📍 123 Shopping St, New York, NY 10001</p>
//             </div>
//           </div>
//         </section>
//       </main>

//       {/* Footer */}
//       <footer className="bg-gray-900 text-white py-12">
//         <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
//           <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
//             <div>
//               <div className="flex items-center space-x-2 mb-4">
//                 <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-2 rounded-lg">
//                   <ShoppingBag className="w-6 h-6" />
//                 </div>
//                 <span className="text-xl font-bold">ShopHub</span>
//               </div>
//               <p className="text-gray-400 text-sm">
//                 Your trusted online shopping destination for quality products and exceptional service.
//               </p>
//             </div>
//             <div>
//               <h4 className="font-bold mb-4">Quick Links</h4>
//               <ul className="space-y-2 text-gray-400 text-sm">
//                 <li><a href="/products" className="hover:text-white transition">All Products</a></li>
//                 <li><a href="/products?category=Men" className="hover:text-white transition">Men Collection</a></li>
//                 <li><a href="/products?category=Women" className="hover:text-white transition">Women Collection</a></li>
//                 <li><a href="/products?category=Shoes" className="hover:text-white transition">Shoes</a></li>
//               </ul>
//             </div>
//             <div>
//               <h4 className="font-bold mb-4">Customer Service</h4>
//               <ul className="space-y-2 text-gray-400 text-sm">
//                 <li><a href="/about" className="hover:text-white transition">About Us</a></li>
//                 <li><a href="mailto:support@shophub.com" className="hover:text-white transition">Contact</a></li>
//                 <li><a href="#" className="hover:text-white transition">Shipping Info</a></li>
//                 <li><a href="#" className="hover:text-white transition">Returns</a></li>
//               </ul>
//             </div>
//             <div>
//               <h4 className="font-bold mb-4">Contact Info</h4>
//               <ul className="space-y-2 text-gray-400 text-sm">
//                 <li>📧 support@shophub.com</li>
//                 <li>📞 +1 (555) 123-4567</li>
//                 <li>📍 123 Shopping St, NY 10001</li>
//               </ul>
//             </div>
//           </div>
//           <div className="border-t border-gray-800 pt-8 text-center text-gray-400 text-sm">
//             <p>&copy; 2026 ShopHub. All rights reserved. Built with ❤️ using Next.js & FastAPI</p>
//           </div>
//         </div>
//       </footer>
//     </div>
//   );
// }
