import { Product } from "@/api/types";
import { create } from "zustand";
import { persist } from "zustand/middleware";
// https://github.com/pmndrs/zustand#typescript-usage
interface Cart {
  items: CartItem[];
  add: (product: Product) => void;
  remove: (product: Product) => void;
  clear: () => void;
}
type CartItem = { product: Product; quantity: number };
export const useCart = create<Cart>()(
  persist(
    (set) => ({
      items: [],
      // if product not in cart - add it to the end, if in it - add quantity by 1 by product id in cart
      // we create new array so react knows it should redraw page.
      add: (product) =>
        set((state) => {
            const inCart = state.items.some((item) => item.product.id === product.id);
            if (!inCart) return { items: [...state.items, { product, quantity: 1 }] };
            return {
            items: state.items.map((item) =>
                item.product.id === product.id ? { ...item, quantity: item.quantity + 1 } : item,
            ),
            };
        }),
      // quantity - 1, rows with 0 disappear from cart
      remove: (product) =>
        set((state) => ({
          items: state.items
            .map((item) => (item.product.id === product.id ? { ...item, quantity: item.quantity - 1 } : item))
            .filter((item) => item.quantity > 0),
        })),
      clear: () => set({ items: [] }),
    }),
    { name: "cart" },
  ),
);

// useCart(cartCount), useCart(cartTotal)
export const cartCount = (cart: Cart) => cart.items.length; // different products, not pieces
export const cartTotal = (cart: Cart) => cart.items.reduce((sum, item) => sum + item.product.price * item.quantity, 0);
