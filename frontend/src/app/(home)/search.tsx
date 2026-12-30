import { getSearch } from "@/api/requests";
import { Category } from "@/api/types";
import { ProductRow } from "@/components/ProductRow";
import { useSearch } from "@/store/search";
import { useInfiniteQuery } from "@tanstack/react-query";
import { Link } from "expo-router";
import { useState } from "react";
import { FlatList, Text, TextInput, View } from "react-native";

export default function Search() {
  const [text, setText] = useState("");
return (
  <View style={{ flex: 1 }}>
    <TextInput value={text} onChangeText={setText} placeholder="Search products and categories" autoFocus style={{ fontSize: 16 }} />
    <Results text={text.length >= 2 ? text : ""} />
  </View>
);
}

// Empty text: RECENT and ALL, otherwise only found categories and products
function Results({ text }: { text: string }) {
    const recent = useSearch((state) => state.recent);
    const addRecent = useSearch((state) => state.addRecent);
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
          {text === "" && recent.length > 0 && <Text>RECENT</Text>}
          {text === "" && recent.map((item) =>
            "price" in item
              ? <ProductRow key={item.name} product={item} onOpen={() => addRecent(item)} />
              : <CategoryRow key={item.name} category={item} />,
          )}
          {text === "" && <Text>ALL</Text>}
          {categories.map((category) => (
            <CategoryRow key={category.id} category={category} />
          ))}
          <Text>{data.pages[0].products.total} products</Text>
        </View>
      }
      data={products}
      keyExtractor={(product) => String(product.id)}
      renderItem={({ item }) => <ProductRow product={item} onOpen={() => addRecent(item)} />}
      onEndReached={() => {
        if (hasNextPage && !isFetching) fetchNextPage();
      }}
    />
  </View>
  );
}

function CategoryRow({ category }: { category: Category }) {
  const addRecent = useSearch((state) => state.addRecent);
  return <Link href={`/categories/${category.id}`} onPress={() => addRecent(category)}>{category.name}</Link>;
}
