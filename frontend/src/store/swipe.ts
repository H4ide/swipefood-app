import { create } from "zustand";
import { persist } from "zustand/middleware";
import { useUser } from "@/store/user";

interface Progress {
  categoryId: number | "finish" | null; // current category, null -> the first one
  positions: Record<number, number>; // category id -> number of swiped cards
  added: number; // how many of the swiped cards were added, the rest were skipped
}
interface Swipe {
  progress: Record<number, Progress>; // user id -> progress
  swipe: (categoryId: number, isAdded: boolean) => void; // to the next card of the category
  goTo: (categoryId: number | "finish") => void; // to another category or to the finish page
  reset: () => void; // to the first card of the first category
}

export const start: Progress = { categoryId: null, positions: {}, added: 0 };

// only the progress of the current user is changed
const change = (state: Swipe, update: (progress: Progress) => Progress) => {
  const { userId } = useUser.getState();
  return { progress: { ...state.progress, [userId]: update({ ...start, ...state.progress[userId] }) } };
};

export const useSwipe = create<Swipe>()(
  persist(
    (set) => ({
      progress: {},
      swipe: (categoryId, isAdded) =>
        set((state) => change(state, ({ positions, added }) => ({
          categoryId,
          positions: { ...positions, [categoryId]: (positions[categoryId] ?? 0) + 1 },
          added: isAdded ? added + 1 : added,
        }))),
      goTo: (categoryId) => set((state) => change(state, (progress) => ({ ...progress, categoryId }))),
      reset: () => set((state) => change(state, () => start)),
    }),
    { name: "swipe" },
  ),
);
