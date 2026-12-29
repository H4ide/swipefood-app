import { useQuery } from "@tanstack/react-query";
import { Stack, useLocalSearchParams } from "expo-router";
import { ScrollView, Text, View } from "react-native";
import { getCategoryDetail} from "@/api/requests";
import { ProductRow } from "@/components/ProductRow";
import { Link } from "expo-router";
export default function CategoryPage() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { data, isPending, error } = useQuery({
    queryKey: ["categories", id],
    queryFn: () => getCategoryDetail(id),
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;

  return (
    <ScrollView>
      <Stack.Screen options={{ title: data.category.name }} />
      {data.aisles.map((aisle) => (
        <View key={aisle.id}>
        <Link href={`/aisles/${aisle.id}`}>{aisle.name}</Link>
        {aisle.products.map((product) => (
            <ProductRow key={product.id} product={product} />
        ))}
        </View>
      ))}
    </ScrollView>
  );
}