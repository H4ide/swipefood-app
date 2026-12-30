import { Text, View, StyleSheet } from "react-native";
import { Link } from "expo-router";
import { getCategories } from "@/api/requests";
import { useQuery } from "@tanstack/react-query";

// example https://tanstack.com/query/latest/docs/framework/react/overview
export default function Categories() {
  const { data, isPending, error} = useQuery({
    queryKey: ["categories"],
    queryFn: getCategories,
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;
  return (
    <View>
      <Link href="/search" style={{ borderWidth: 1, padding: 8 }}>Search products and categories</Link>
      {data.map((category) => (
        <Link  key={category.id} href={`/categories/${category.id}`}>{category.name}</Link >
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
  },
});
