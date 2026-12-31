import { Tabs } from "expo-router";
import { useFonts } from "@expo-google-fonts/dm-sans/useFonts";
import { DMSans_400Regular } from "@expo-google-fonts/dm-sans/400Regular";
import { DMSans_500Medium } from "@expo-google-fonts/dm-sans/500Medium";
import { DMSans_600SemiBold } from "@expo-google-fonts/dm-sans/600SemiBold";
import { DMSans_700Bold } from "@expo-google-fonts/dm-sans/700Bold";
import { DMSans_800ExtraBold } from "@expo-google-fonts/dm-sans/800ExtraBold";
import {
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'
import { useItems } from "@/store/cart";

const queryClient = new QueryClient()

export default function RootLayout() {
  const items = useItems();
  const [loaded, error] = useFonts({
    DMSans_400Regular,
    DMSans_500Medium,
    DMSans_600SemiBold,
    DMSans_700Bold,
    DMSans_800ExtraBold,
  });

  if (!loaded && !error) return null;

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
