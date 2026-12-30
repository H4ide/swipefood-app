import { Stack } from "expo-router";
export const unstable_settings = { anchor: "index" };
export default function CartLayout() {
  return <Stack>
  <Stack.Screen name="index" options={{ title: "Cart" }} />
  <Stack.Screen name="orders/[number]" options={{ title: "Order" }} />
  <Stack.Screen name="placed" options={{ title: "Order placed" }} />
  <Stack.Screen name="products/[id]" options={{ title: "" }} />
</Stack>;
}