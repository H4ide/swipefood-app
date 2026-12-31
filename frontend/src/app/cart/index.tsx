import { cartTotal, useCart, useItems } from "@/store/cart";
import { Button, ScrollView, Text, View } from "react-native";
import { SetQuantity } from "@/components/SetQuantity";
import { Link, router, useLocalSearchParams } from "expo-router";
import { useQuery } from "@tanstack/react-query";
import { getOrders } from "@/api/requests";
import { useSwipe } from "@/store/swipe";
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
  const items = useItems();
  const total = cartTotal(items);
  const clear = useCart((state) => state.clear);
  const reset = useSwipe((state) => state.reset);

  if (items.length === 0) return <Text>Cart is empty</Text>;

  // the order is not saved anywhere, only shown on the next page
  const checkout = () => {
    router.push(`/cart/placed?count=${items.length}&total=${total.toFixed(2)}`);
    clear();
    reset(); // new order, swipe starts from the first card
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
      <Button title={`Checkout: ${items.length} items`} onPress={checkout} />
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
    {data.items.map((order) => {
      const more = order.item_count - order.preview.length; // preview: first two products
      return (
        <View key={order.number}>
          <Link href={`/cart/orders/${order.number}`}>
            Order {order.number}: {order.item_count} items, ${order.total_price.toFixed(2)}
          </Link>
          <Text>
            {order.preview.map((product) => product.name).join(", ")}
            {more > 0 && ` and ${more} more`}
          </Text>
        </View>
      );
    })}
  </ScrollView>;
}