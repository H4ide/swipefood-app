import { useInfiniteQuery } from "@tanstack/react-query";
import { Stack, useLocalSearchParams } from "expo-router";
import { FlatList, Text, View } from "react-native";
import { getAisleProducts} from "@/api/requests";
import { ProductRow } from "@/components/ProductRow";

export default function AislePage() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { data, isPending, error, fetchNextPage, hasNextPage, isFetching } = useInfiniteQuery({
    queryKey: ["aisles", id],
    queryFn: ({ pageParam }) => getAisleProducts(id, pageParam),
    initialPageParam: 0,
  getNextPageParam: (last) => {
    const next = last.offset + last.limit;
    return next < last.total ? next : undefined;
  },
});


  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;
  const products  = data.pages.flatMap((page) => page.items);

  return (
  <View style={{ flex: 1 }}>
    <Stack.Screen options={{ title: products[0].aisle_name }} />
    <Text>{data.pages[0].total} products</Text>
    <FlatList
      data={products}
      keyExtractor={(product) => String(product.id)}
      renderItem={({ item }) => <ProductRow product={item} />}
      onEndReached={() => {
        if (hasNextPage && !isFetching) fetchNextPage();
      }}
    />
  </View>
);
}