import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Button, ScrollView, Text, View } from "react-native";
import { getRecModels, getRecommendations } from "@/api/requests";
import { ChooseModel } from "@/components/ChooseModel";
import { currentModel, useUser } from "@/store/user";

// First the list of models, then recommendations of the chosen one
export default function Swipe() {
  const [isChoosing, setIsChoosing] = useState(false);
  const modelId = useUser((state) => state.modelIds[state.userId]);
  const { data: models, isPending, error } = useQuery({ queryKey: ["rec-models"], queryFn: getRecModels });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;

  const model = currentModel(models, modelId);

  return (
    <View style={{ flex: 1 }}>
      <Button title={`Model: ${model.name}`} onPress={() => setIsChoosing(true)} />
      {isChoosing && <ChooseModel models={models} current={model} onClose={() => setIsChoosing(false)} />}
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
