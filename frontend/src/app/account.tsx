import { useQuery } from "@tanstack/react-query";
import { Link } from "expo-router";
import { useState } from "react";
import { Button, ScrollView, Text, View } from "react-native";
import { getRecModels } from "@/api/requests";
import { ChooseUser } from "@/components/ChooseUser";
import { cartCount, cartTotal, useCart } from "@/store/cart";
import { currentModel, useUser } from "@/store/user";

export default function Account() {
  const [isChoosing, setIsChoosing] = useState(false);
  const userId = useUser((state) => state.userId);
  const modelId = useUser((state) => state.modelIds[state.userId]);
  const count = useCart(cartCount);
  const total = useCart(cartTotal);
  const { data: models } = useQuery({ queryKey: ["rec-models"], queryFn: getRecModels });

  return (
    <ScrollView>
      <Text>User #{userId}</Text>
      <Button title="Switch user" onPress={() => setIsChoosing(true)} />
      {isChoosing && <ChooseUser onClose={() => setIsChoosing(false)} />}

      <Row title="Items in cart" value={count} />
      <Row title="Cart total" value={`$${total.toFixed(2)}`} />
      <Row title="Recommendation model" value={models && currentModel(models, modelId).name} />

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
