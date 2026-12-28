import { useQuery } from "@tanstack/react-query";
import { Link, Stack, useLocalSearchParams } from "expo-router";
import { ScrollView, Text, View } from "react-native";
import { getAisleProducts} from "@/api/requests";

export default function AislePage() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { data, isPending, error } = useQuery({
    queryKey: ["aisles", id],
    queryFn: () => getAisleProducts(id),
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;

  return (
    <ScrollView>
        <Stack.Screen options={{ title: data.items[0].aisle_name }} />
        <Text>{data.total} products</Text>
        {data.items.map((product) => (
            <Link key={product.id} href={`/products/${product.id}`}>- {product.name}</Link>
        ))}
    </ScrollView>
  );
}