import { create } from "zustand";
import { persist } from "zustand/middleware";

interface User {
  userId: number;
  setUserId: (userId: number) => void;
}

export const useUser = create<User>()(
  persist(
    (set) => ({
      userId: 1,
      setUserId: (userId) => set({ userId }),
    }),
    { name: "user" },
  ),
);