import { create } from "zustand";
import { persist } from "zustand/middleware";

interface User {
  userId: number;
  recent: number[]; // last 3 chosen users, newest first
  setUserId: (userId: number) => void;
}

export const useUser = create<User>()(
  persist(
    (set) => ({
      userId: 1,
      recent: [1],
      setUserId: (userId) =>
        set((state) => ({
          userId,
          recent: [userId, ...state.recent.filter((id) => id !== userId)].slice(0, 3),
        })),
    }),
    { name: "user" },
  ),
);