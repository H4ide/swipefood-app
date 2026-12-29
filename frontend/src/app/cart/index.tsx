import { useCart } from "@/store/cart";
import { ScrollView, Text, View } from "react-native";
import { SetQuantity } from "@/components/SetQuantity";

export default function Cart() {
  const items = useCart((state) => state.items);

  if (items.length === 0) return <Text>Cart is empty</Text>;
  const total = items.reduce((sum, item) => sum + item.product.price * item.quantity, 0);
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
    </ScrollView>
  );
}