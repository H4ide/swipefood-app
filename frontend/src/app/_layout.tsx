import { Stack } from "expo-router";
import { Tabs } from "expo-router";

export default function RootLayout() {
  return (
      <Tabs screenOptions={{ headerShown: false, tabBarStyle: { height: 54 }}}>
      <Tabs.Screen name="(home)" options={{ title: "Home" }} />
      <Tabs.Screen name="swipe" options={{ title: "Swipe" }} />
      <Tabs.Screen name="account" options={{ title: "Account" }} />
      <Tabs.Screen name="cart" options={{ title: "Cart" }} />
    </Tabs>
) 
}
