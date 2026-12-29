import { Link } from "expo-router";
import { Text, View } from "react-native";
import { Product } from "@/api/types";
import { SetQuantity } from "@/components/SetQuantity";

// One product in any list: name (opens product page), price and "- 1 +"
// from="/cart": product page opens inside the Cart tab
export function ProductRow({ product, from = "" }: { product: Product; from?: "" | "/cart" }) {
  return (
    <View style={{ flexDirection: "row", alignItems: "center" }}>
      <Link style={{ flex: 1 }} href={`${from}/products/${product.id}`}>{product.name}</Link>
      <Text>${product.price.toFixed(2)}</Text>
      <SetQuantity product={product} />
    </View>
  );
}
