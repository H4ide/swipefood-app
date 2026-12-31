import { Product } from "@/api/types";
import { create } from "zustand";
import { persist } from "zustand/middleware";
import { useUser } from "@/store/user";
// https://github.com/pmndrs/zustand#typescript-usage
interface Cart {
  carts: Record<number, CartItem[]>; // user id -> products in the cart
  add: (product: Product, quantity?: number) => void;
  remove: (product: Product) => void;
  clear: () => void;
}
type CartItem = { product: Product; quantity: number };

// new state where only the cart of the current user is changed
const change = (state: Cart, update: (items: CartItem[]) => CartItem[]) => {
  const { userId } = useUser.getState();
  return { carts: { ...state.carts, [userId]: update(state.carts[userId] ?? []) } };
};

export const useCart = create<Cart>()(
  persist(
    (set) => ({
      carts: {},
      // if product not in cart - add it to the end, if in it - increase its quantity (by 1 if not given)
      // we create new array so react knows it should redraw page.
      add: (product, quantity = 1) =>
        set((state) => change(state, (items) => {
          const inCart = items.some((item) => item.product.id === product.id);
          if (!inCart) return [...items, { product, quantity }];
          return items.map((item) =>
            item.product.id === product.id ? { ...item, quantity: item.quantity + quantity } : item,
          );
        })),
      // quantity - 1, rows with 0 disappear from cart
      remove: (product) =>
        set((state) => change(state, (items) =>
          items
            .map((item) => (item.product.id === product.id ? { ...item, quantity: item.quantity - 1 } : item))
            .filter((item) => item.quantity > 0),
        )),
      clear: () => set((state) => change(state, () => [])),
    }),
    { name: "cart" },
  ),
);

// products in the cart of the current user
export const useItems = () => {
  const userId = useUser((state) => state.userId);
  return useCart((state) => state.carts[userId]) ?? [];
};

export const cartTotal = (items: CartItem[]) => items.reduce((sum, item) => sum + item.product.price * item.quantity, 0);
