import { create } from 'zustand';
import api from '@/lib/api';

interface CartItem {
  id: string;
  product_id: string;
  product_name: string;
  product_image: string;
  price: number;
  quantity: number;
  selected_size: string;
  subtotal: number;
}

interface CartStore {
  items: CartItem[];
  loading: boolean;
  fetchCart: () => Promise<void>;
  addToCart: (productId: string, quantity: number, size: string) => Promise<void>;
  removeFromCart: (itemId: string) => Promise<void>;
  updateQuantity: (itemId: string, quantity: number) => Promise<void>;
  clearCart: () => Promise<void>;
  getTotal: () => number;
}

export const useCartStore = create<CartStore>((set, get) => ({
  items: [],
  loading: false,

  fetchCart: async () => {
    try {
      set({ loading: true });
      const response = await api.get('/api/cart/');
      set({ items: response.data, loading: false });
    } catch (error) {
      console.error('Failed to fetch cart:', error);
      set({ loading: false });
    }
  },

  addToCart: async (productId: string, quantity: number, size: string) => {
    try {
      await api.post('/api/cart/add', {
        product_id: productId,
        quantity,
        selected_size: size,
      });
      await get().fetchCart();
    } catch (error) {
      console.error('Failed to add to cart:', error);
      throw error;
    }
  },

  removeFromCart: async (itemId: string) => {
    try {
      await api.delete(`/api/cart/${itemId}`);
      await get().fetchCart();
    } catch (error) {
      console.error('Failed to remove from cart:', error);
      throw error;
    }
  },

  updateQuantity: async (itemId: string, quantity: number) => {
    try {
      await api.put(`/api/cart/${itemId}`, { quantity });
      await get().fetchCart();
    } catch (error) {
      console.error('Failed to update quantity:', error);
      throw error;
    }
  },

  clearCart: async () => {
    try {
      await api.delete('/api/cart/');
      set({ items: [] });
    } catch (error) {
      console.error('Failed to clear cart:', error);
      throw error;
    }
  },

  getTotal: () => {
    return get().items.reduce((total, item) => total + item.subtotal, 0);
  },
}));
