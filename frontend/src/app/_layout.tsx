import { Tabs } from "expo-router";
import {
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'
import { useItems } from "@/store/cart";

const queryClient = new QueryClient()

export default function RootLayout() {
  const items = useItems();

  return (
    <QueryClientProvider client={queryClient}>
      <Tabs screenOptions={{ headerShown: false, tabBarStyle: { height: 54 } }}>
        <Tabs.Screen name="(home)" options={{ title: "Home" }} />
        <Tabs.Screen name="swipe" options={{ title: "Swipe" }} />
        <Tabs.Screen name="account" options={{ title: "Account", headerShown: true }} />
        <Tabs.Screen name="cart" options={{ title: "Cart", tabBarBadge: items.length || undefined }} />
      </Tabs>
    </QueryClientProvider>
  );
}
