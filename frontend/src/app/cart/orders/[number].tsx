import { useQuery } from "@tanstack/react-query";
import { router, Stack, useLocalSearchParams } from "expo-router";
import { Button, ScrollView, Text } from "react-native";
import { getOrder } from "@/api/requests";
import { ProductRow } from "@/components/ProductRow";
import { useCart } from "@/store/cart";
import { useUser } from "@/store/user";

export default function OrderPage() {
  const { number } = useLocalSearchParams<{ number: string }>();
  const userId = useUser((state) => state.userId);
  const add = useCart((state) => state.add);
  const { data, isPending, error } = useQuery({
    queryKey: ["orders", userId, number],
    queryFn: () => getOrder(userId, number),
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;

  // all products of the order -> cart, then open the cart
  const reorder = () => {
    data.items.forEach((product) => add(product));
    router.dismissTo("/cart");
  };

  return (
    <ScrollView>
      <Stack.Screen options={{ title: `Order ${data.number}` }} />
      <Text>{data.items.length} items, ${data.total_price.toFixed(2)}</Text>
      <Button title="Reorder" onPress={reorder} />
      {data.items.map((product) => (
        <ProductRow key={product.id} product={product} from="/cart" />
      ))}
    </ScrollView>
  );
}
