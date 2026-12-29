import { getSearch } from "@/api/requests";
import { ProductRow } from "@/components/ProductRow";
import { useInfiniteQuery } from "@tanstack/react-query";
import { Link } from "expo-router";
import { useState } from "react";
import { FlatList, Text, TextInput, View } from "react-native";

export default function Search() {
  const [text, setText] = useState("");
return (
  <View style={{ flex: 1 }}>
    <TextInput value={text} onChangeText={setText} placeholder="Search" autoFocus style={{ fontSize: 16 }} />
    {text.length >= 2 && <Results text={text} />}
  </View>
);
}

function Results({ text }: { text: string }) {

    const { data, isPending, error, fetchNextPage, hasNextPage, isFetching } = useInfiniteQuery({
      queryKey: ["search", text],
      queryFn: ({ pageParam }) => getSearch(text, pageParam),
      initialPageParam: 0,
      getNextPageParam: (last) => {
        const next = last.products.offset + last.products.limit;
        return next < last.products.total ? next : undefined;
      },
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;
  const products = data.pages.flatMap((page) => page.products.items);
  const categories = data.pages[0].categories;
  if (categories.length === 0 && products.length === 0) return <Text>Nothing found</Text>;

  return (
  <View style={{ flex: 1 }}>
    <FlatList
      ListHeaderComponent={
        <View>
          {categories.map((category) => (
            <Link key={category.id} href={`/categories/${category.id}`}>{category.name}</Link>
          ))}
          <Text>{data.pages[0].products.total} products</Text>
        </View>
      }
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