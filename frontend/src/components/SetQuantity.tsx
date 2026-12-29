import { Button, Text, View } from "react-native";
import { Product } from "@/api/types";
import { useCart } from "@/store/cart";

// Not in the cart: "+", in the cart: "- 1 +"
export function SetQuantity({ product }: { product: Product }) {
  const row = useCart((state) => state.items.find((item) => item.product.id === product.id));
  const add = useCart((state) => state.add);
  const remove = useCart((state) => state.remove);

  if (!row) return <Button title="+" onPress={() => add(product)} />;

  return (
    <View style={{ flexDirection: "row", alignItems: "center" }}>
      <Button title="-" onPress={() => remove(product)} />
      <Text>{row.quantity}</Text>
      <Button title="+" onPress={() => add(product)} />
    </View>
  );
}