import { create } from "zustand";
import { persist } from "zustand/middleware";
import { Category, Product } from "@/api/types";

interface Search {
  recent: (Category | Product)[]; // last 3 opened from the search, newest first
  addRecent: (opened: Category | Product) => void;
}

export const useSearch = create<Search>()(
  persist(
    (set) => ({
      recent: [],
      // compare names too: a category and a product can have the same id
      addRecent: (opened) =>
        set((state) => ({
          recent: [
            opened,
            ...state.recent.filter((item) => item.id !== opened.id || item.name !== opened.name),
          ].slice(0, 3),
        })),
    }),
    { name: "search" },
  ),
);
