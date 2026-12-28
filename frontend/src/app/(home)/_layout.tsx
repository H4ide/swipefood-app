import { Stack } from "expo-router";
export const unstable_settings = { anchor: "index" };

export default function HomeLayout() {
  return <Stack>
  <Stack.Screen name="categories/[id]" options={{ title: "" }} />
  <Stack.Screen name="index" options={{ title: "All categories" }} />
  <Stack.Screen name="search" options={{ title: "" }} />
  <Stack.Screen name="aisles/[id]" options={{ title: "" }} />
  <Stack.Screen name="products/[id]" options={{ title: "" }} />
</Stack>;
}