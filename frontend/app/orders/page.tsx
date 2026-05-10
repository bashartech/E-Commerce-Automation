'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import Navbar from '@/components/Navbar';
import { useAuth } from '@/lib/auth-context';
import api from '@/lib/api';
import {
  Package,
  Loader2,
  ShoppingBag,
  MapPin,
  CreditCard,
  Calendar,
  ChevronDown,
  ChevronUp,
  Truck,
  CheckCircle,
  Clock,
  XCircle,
} from 'lucide-react';
import { cn } from '@/lib/utils';

interface OrderItem {
  product_id: string;
  product_name: string;
  quantity: number;
  size: string;
  price_at_purchase: number;
}

interface Order {
  id: string;
  order_number: string;
  total_amount: number;
  status: string;
  payment_method: string;
  payment_status: string;
  shipping_address: any;
  items: OrderItem[];
  created_at: string;
}

export default function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [expandedOrder, setExpandedOrder] = useState<string | null>(null);
  const { isAuthenticated } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login');
      return;
    }
    fetchOrders();
  }, [isAuthenticated, router]);

  const fetchOrders = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/orders/');
      setOrders(response.data);
    } catch (error) {
      console.error('Failed to fetch orders:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusConfig = (status: string) => {
    const configs: { [key: string]: { color: string; bg: string; icon: any; label: string } } = {
      pending: { color: 'text-yellow-700', bg: 'bg-yellow-100 border-yellow-200', icon: Clock, label: 'Pending' },
      confirmed: { color: 'text-blue-700', bg: 'bg-blue-100 border-blue-200', icon: CheckCircle, label: 'Confirmed' },
      shipped: { color: 'text-purple-700', bg: 'bg-purple-100 border-purple-200', icon: Truck, label: 'Shipped' },
      delivered: { color: 'text-green-700', bg: 'bg-green-100 border-green-200', icon: CheckCircle, label: 'Delivered' },
      cancelled: { color: 'text-red-700', bg: 'bg-red-100 border-red-200', icon: XCircle, label: 'Cancelled' },
    };
    return configs[status] || configs.pending;
  };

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
      transition: { duration: 0.3 },
    },
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-32 flex items-center justify-center">
          <Loader2 className="w-12 h-12 text-blue-600 animate-spin" />
        </div>
      </div>
    );
  }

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
            <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-2">My Orders</h1>
            <p className="text-xl text-gray-600">
              {orders.length} {orders.length === 1 ? 'order' : 'orders'} placed
            </p>
          </motion.div>

          {orders.length === 0 ? (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="bg-white rounded-2xl shadow-lg p-12 text-center"
            >
              <motion.div
                animate={{ rotate: [0, -10, 10, -10, 0] }}
                transition={{ repeat: Infinity, duration: 2, repeatDelay: 1 }}
                className="text-8xl mb-6"
              >
                📦
              </motion.div>
              <h2 className="text-2xl font-bold text-gray-900 mb-4">No orders yet</h2>
              <p className="text-gray-600 mb-8">Start shopping to see your orders here</p>
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => router.push('/products')}
                className="inline-flex items-center space-x-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white px-8 py-4 rounded-xl font-bold text-lg hover:shadow-2xl transition-all"
              >
                <ShoppingBag className="w-6 h-6" />
                <span>Start Shopping</span>
              </motion.button>
            </motion.div>
          ) : (
            <motion.div
              variants={containerVariants}
              initial="hidden"
              animate="visible"
              className="space-y-6"
            >
              {orders.map((order) => {
                const statusConfig = getStatusConfig(order.status);
                const StatusIcon = statusConfig.icon;
                const isExpanded = expandedOrder === order.id;

                return (
                  <motion.div
                    key={order.id}
                    variants={itemVariants}
                    layout
                    className="bg-white rounded-2xl shadow-lg overflow-hidden hover:shadow-xl transition-shadow"
                  >
                    {/* Order Header */}
                    <div className="p-6 border-b border-gray-100">
                      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                        <div className="flex items-start space-x-4">
                          <div className="bg-gradient-to-br from-blue-100 to-purple-100 p-3 rounded-xl">
                            <Package className="w-6 h-6 text-blue-600" />
                          </div>
                          <div>
                            <h3 className="text-xl font-bold text-gray-900">
                              Order #{order.order_number}
                            </h3>
                            <div className="flex items-center space-x-2 text-sm text-gray-600 mt-1">
                              <Calendar className="w-4 h-4" />
                              <span>{new Date(order.created_at).toLocaleDateString('en-US', {
                                year: 'numeric',
                                month: 'long',
                                day: 'numeric'
                              })}</span>
                            </div>
                          </div>
                        </div>

                        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-4">
                          <div className={cn(
                            'inline-flex items-center space-x-2 px-4 py-2 rounded-xl border-2 font-semibold',
                            statusConfig.bg,
                            statusConfig.color
                          )}>
                            <StatusIcon className="w-5 h-5" />
                            <span>{statusConfig.label}</span>
                          </div>

                          <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={() => setExpandedOrder(isExpanded ? null : order.id)}
                            className="flex items-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-xl font-semibold hover:bg-gray-200 transition-all"
                          >
                            <span>{isExpanded ? 'Hide' : 'View'} Details</span>
                            {isExpanded ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
                          </motion.button>
                        </div>
                      </div>
                    </div>

                    {/* Order Details - Expandable */}
                    <AnimatePresence>
                      {isExpanded && (
                        <motion.div
                          initial={{ height: 0, opacity: 0 }}
                          animate={{ height: 'auto', opacity: 1 }}
                          exit={{ height: 0, opacity: 0 }}
                          transition={{ duration: 0.3 }}
                          className="overflow-hidden"
                        >
                          <div className="p-6 space-y-6 bg-gray-50">
                            {/* Items List */}
                            <div>
                              <h4 className="font-bold text-gray-900 mb-4 flex items-center space-x-2">
                                <ShoppingBag className="w-5 h-5" />
                                <span>Order Items</span>
                              </h4>
                              <div className="space-y-3">
                                {order.items.map((item, index) => (
                                  <motion.div
                                    key={index}
                                    initial={{ opacity: 0, x: -20 }}
                                    animate={{ opacity: 1, x: 0 }}
                                    transition={{ delay: index * 0.1 }}
                                    className="flex items-center justify-between bg-white p-4 rounded-xl"
                                  >
                                    <div className="flex items-center space-x-4">
                                      <div className="w-16 h-16 bg-gradient-to-br from-gray-100 to-gray-200 rounded-lg flex items-center justify-center">
                                        <span className="text-2xl">📦</span>
                                      </div>
                                      <div>
                                        <h5 className="font-semibold text-gray-900">{item.product_name}</h5>
                                        <p className="text-sm text-gray-600">
                                          Size: {item.size} • Qty: {item.quantity}
                                        </p>
                                      </div>
                                    </div>
                                    <div className="text-right">
                                      <p className="font-bold text-gray-900">
                                        ${(item.price_at_purchase * item.quantity).toFixed(2)}
                                      </p>
                                      <p className="text-sm text-gray-600">
                                        ${item.price_at_purchase} each
                                      </p>
                                    </div>
                                  </motion.div>
                                ))}
                              </div>
                            </div>

                            {/* Shipping & Payment Info */}
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                              {/* Shipping Address */}
                              <div className="bg-white p-6 rounded-xl">
                                <h4 className="font-bold text-gray-900 mb-4 flex items-center space-x-2">
                                  <MapPin className="w-5 h-5 text-blue-600" />
                                  <span>Shipping Address</span>
                                </h4>
                                <div className="text-gray-700 space-y-1">
                                  <p className="font-semibold">{order.shipping_address.full_name}</p>
                                  <p>{order.shipping_address.address_line1}</p>
                                  {order.shipping_address.address_line2 && (
                                    <p>{order.shipping_address.address_line2}</p>
                                  )}
                                  <p>
                                    {order.shipping_address.city}, {order.shipping_address.state}{' '}
                                    {order.shipping_address.postal_code}
                                  </p>
                                  <p>{order.shipping_address.country}</p>
                                  {order.shipping_address.phone && (
                                    <p className="text-sm text-gray-600 mt-2">
                                      Phone: {order.shipping_address.phone}
                                    </p>
                                  )}
                                </div>
                              </div>

                              {/* Payment Info */}
                              <div className="bg-white p-6 rounded-xl">
                                <h4 className="font-bold text-gray-900 mb-4 flex items-center space-x-2">
                                  <CreditCard className="w-5 h-5 text-purple-600" />
                                  <span>Payment Details</span>
                                </h4>
                                <div className="space-y-3">
                                  <div className="flex justify-between">
                                    <span className="text-gray-600">Payment Method</span>
                                    <span className="font-semibold text-gray-900 uppercase">
                                      {order.payment_method}
                                    </span>
                                  </div>
                                  <div className="flex justify-between">
                                    <span className="text-gray-600">Payment Status</span>
                                    <span className={cn(
                                      'font-semibold uppercase',
                                      order.payment_status === 'paid' ? 'text-green-600' : 'text-yellow-600'
                                    )}>
                                      {order.payment_status}
                                    </span>
                                  </div>
                                  <div className="border-t pt-3 flex justify-between items-center">
                                    <span className="text-lg font-bold text-gray-900">Total Amount</span>
                                    <span className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                                      ${order.total_amount.toFixed(2)}
                                    </span>
                                  </div>
                                </div>
                              </div>
                            </div>
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>

                    {/* Order Summary Footer */}
                    <div className="p-6 bg-gradient-to-r from-gray-50 to-gray-100 flex items-center justify-between">
                      <div className="flex items-center space-x-6">
                        <div>
                          <p className="text-sm text-gray-600">Items</p>
                          <p className="font-bold text-gray-900">{order.items.length}</p>
                        </div>
                        <div className="h-8 w-px bg-gray-300"></div>
                        <div>
                          <p className="text-sm text-gray-600">Payment</p>
                          <p className="font-bold text-gray-900 uppercase">{order.payment_method}</p>
                        </div>
                      </div>
                      <div className="text-right">
                        <p className="text-sm text-gray-600">Total</p>
                        <p className="text-2xl font-bold text-gray-900">${order.total_amount.toFixed(2)}</p>
                      </div>
                    </div>
                  </motion.div>
                );
              })}
            </motion.div>
          )}
        </div>
      </main>
    </div>
  );
}
