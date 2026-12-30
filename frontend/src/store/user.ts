import { create } from "zustand";
import { persist } from "zustand/middleware";
import { RecModel } from "@/api/types";

interface User {
  userId: number;
  recent: number[]; // last 3 chosen users, newest first
  modelIds: Record<number, string>; // user id -> chosen model
  setUserId: (userId: number) => void;
  setModelId: (modelId: string) => void;
}

export const useUser = create<User>()(
  persist(
    (set) => ({
      userId: 1,
      recent: [1],
      modelIds: {},
      setUserId: (userId) =>
        set((state) => ({
          userId,
          recent: [userId, ...state.recent.filter((id) => id !== userId)].slice(0, 3),
        })),
      setModelId: (modelId) =>
        set((state) => ({ modelIds: { ...state.modelIds, [state.userId]: modelId } })),
    }),
    { name: "user" },
  ),
);

// chosen model, or the default one if nothing is chosen or the server no longer has it
export const currentModel = (models: RecModel[], modelId: string | undefined) =>
  models.find((model) => model.id === modelId) ?? models.find((model) => model.is_default) ?? models[0];
