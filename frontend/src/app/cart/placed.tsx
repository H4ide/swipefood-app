import { useQuery } from "@tanstack/react-query";
import { router, useLocalSearchParams } from "expo-router";
import { Button, Text, View } from "react-native";
import { getOrders } from "@/api/requests";
import { useUser } from "@/store/user";

// After checkout: /cart/placed?count=3&total=3.00
export default function OrderPlaced() {
  const { count, total } = useLocalSearchParams<{ count: string; total: string }>();
  const userId = useUser((state) => state.userId);
  const { data } = useQuery({ 
    queryKey: ["orders", userId], 
    queryFn: () => getOrders(userId) });

  return (
    <View>
      {data && <Text>Order {data.total + 1}</Text>}
      <Text>{count} items, ${total}</Text>
      <Button title="My orders" onPress={() => router.dismissTo("/cart?view=orders")} />
    </View>
  );
}
