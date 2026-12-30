import { cartCount, cartTotal, useCart } from "@/store/cart";
import { Button, ScrollView, Text, View } from "react-native";
import { SetQuantity } from "@/components/SetQuantity";
import { Link, router, useLocalSearchParams } from "expo-router";
import { useQuery } from "@tanstack/react-query";
import { getOrders } from "@/api/requests";
import { useUser } from "@/store/user";

export default function Cart() {
  // /cart?view=orders or just /cart
  const { view } = useLocalSearchParams<{ view?: string }>();
  return (
    <View style={{ flex: 1 }}>
      <View style={{ flexDirection: "row" }}>
        <Button title="Cart" disabled={view !== "orders"} onPress={() => router.setParams({ view: undefined })} />
        <Button title="Orders" disabled={view === "orders"} onPress={() => router.setParams({ view: "orders" })} />
      </View>
      {view === "orders" ? <Orders /> : <CartProducts />}
    </View>
  );
}

function CartProducts() {
  const items = useCart((state) => state.items);
  const count = useCart(cartCount);
  const total = useCart(cartTotal);
  const clear = useCart((state) => state.clear);

  if (items.length === 0) return <Text>Cart is empty</Text>;

  // the order is not saved anywhere, only shown on the next page
  const checkout = () => {
    router.push(`/cart/placed?count=${count}&total=${total.toFixed(2)}`);
    clear();
  };

  return (
    <ScrollView>
      {items.map((item) => (
        <View key={item.product.id} style={{ flexDirection: "row", alignItems: "center" }}>
          <Text style={{ flex: 1 }}>{item.product.name}</Text>
          <Text>${item.product.price.toFixed(2)}</Text>
          <SetQuantity product={item.product} />
        </View>
      ))}
      <Text>Total: ${total.toFixed(2)}</Text>
      <Button title={`Checkout: ${count} items`} onPress={checkout} />
    </ScrollView>
  );
}

function Orders() {
  const userId = useUser((state) => state.userId);
  const { data, isPending, error } = useQuery({
    queryKey: ["orders", userId],
    queryFn: () => getOrders(userId),
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;
  return <ScrollView>
    {data.items.map((order) => (
      <Link key={order.number} href={`/cart/orders/${order.number}`}>
        Order {order.number}: {order.item_count} items, ${order.total_price.toFixed(2)}
      </Link>
    ))}
  </ScrollView>;
}