import { useQuery } from "@tanstack/react-query";
import { ScrollView, Text, View } from "react-native";
import { getRecModels, getRecommendations } from "@/api/requests";
import { useUser } from "@/store/user";

// First the list of models, then recommendations of the default one
export default function Swipe() {
  const { data, isPending, error } = useQuery({ queryKey: ["rec-models"], queryFn: getRecModels });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;

  const model = data.find((model) => model.is_default) ?? data[0];

  return (
    <View style={{ flex: 1 }}>
      <Text>Model: {model.name}</Text>
      <Recommendations model={model.id} />
    </View>
  );
}

function Recommendations({ model }: { model: string }) {
  const userId = useUser((state) => state.userId);
  const { data, isPending, error } = useQuery({
    queryKey: ["recommendations", userId, model],
    queryFn: () => getRecommendations(userId, model),
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;

  return (
    <ScrollView>
      {data.categories.map(({ category, products }) => (
        <View key={category.id}>
          <Text>{category.name}: {products.length} products</Text>
          {products.map((product) => (
            <Text key={product.id}>- {product.name}</Text>
          ))}
        </View>
      ))}
    </ScrollView>
  );
}
