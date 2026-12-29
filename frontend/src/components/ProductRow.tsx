import { Link } from "expo-router";
import { Text, View } from "react-native";
import { Product } from "@/api/types";
import { SetQuantity } from "@/components/SetQuantity";

// One product in any list: name (opens product page), price and "- 1 +"
export function ProductRow({ product }: { product: Product }) {
  return (
    <View style={{ flexDirection: "row", alignItems: "center" }}>
      <Link style={{ flex: 1 }} href={`/products/${product.id}`}>{product.name}</Link>
      <Text>${product.price.toFixed(2)}</Text>
      <SetQuantity product={product} />
    </View>
  );
}
