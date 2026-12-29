import { useQuery } from "@tanstack/react-query";
import { Link } from "expo-router";
import { useState } from "react";
import { Button, ScrollView, Text, View } from "react-native";
import { getRecModels } from "@/api/requests";
import { ChooseUser } from "@/components/ChooseUser";
import { useCart } from "@/store/cart";
import { useUser } from "@/store/user";

export default function Account() {
  const [isChoosing, setIsChoosing] = useState(false);
  const userId = useUser((state) => state.userId);
  const items = useCart((state) => state.items);
  const { data: models } = useQuery({ queryKey: ["rec-models"], queryFn: getRecModels });

  const count = items.reduce((sum, item) => sum + item.quantity, 0);
  const total = items.reduce((sum, item) => sum + item.product.price * item.quantity, 0);

  return (
    <ScrollView>
      <Text>User #{userId}</Text>
      <Button title="Switch user" onPress={() => setIsChoosing(true)} />
      {isChoosing && <ChooseUser onClose={() => setIsChoosing(false)} />}

      <Row title="Items in cart" value={count} />
      <Row title="Cart total" value={`$${total.toFixed(2)}`} />
      <Row title="Recommendation model" value={models?.find((model) => model.is_default)?.name} />

      <Link href="/cart?view=orders">Order history</Link>
    </ScrollView>
  );
}

function Row({ title, value }: { title: string; value?: string | number }) {
  return (
    <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
      <Text>{title}</Text>
      <Text>{value}</Text>
    </View>
  );
}
