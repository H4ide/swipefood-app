import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Button, Text, View } from "react-native";
import { getRecModels, getRecommendations } from "@/api/requests";
import { LayoutCategory } from "@/api/types";
import { ChooseModel } from "@/components/ChooseModel";
import { useCart } from "@/store/cart";
import { start, useSwipe } from "@/store/swipe";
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

// One card of the current category
function Recommendations({ model }: { model: string }) {
  const userId = useUser((state) => state.userId);
  const { categoryId, positions } = useSwipe((state) => state.progress[userId]) ?? start;
  const swipe = useSwipe((state) => state.swipe);
  const goTo = useSwipe((state) => state.goTo);
  const reset = useSwipe((state) => state.reset);
  const add = useCart((state) => state.add);
  const { data, isPending, error } = useQuery({
    queryKey: ["recommendations", userId, model],
    queryFn: () => getRecommendations(userId, model),
    //staleTime: Infinity, // always same for this user and model
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;

  const position = (item: LayoutCategory) => positions[item.category.id] ?? 0;
  const hasCards = (item: LayoutCategory) => position(item) < item.products.length;

  const left = data.categories.filter(hasCards);

  // cards left in skipped categories -> continue with them, nothing left -> all cards again
  const startOver = () => (left.length > 0 ? goTo(left[0].category.id) : reset());

  if (categoryId === "finish" || left.length === 0) return (
    <View>
      <Text>Finish</Text>
      <Button title="Start over" onPress={startOver} />
    </View>
  );

  const current = data.categories.find((item) => item.category.id === categoryId) ?? data.categories[0];
  const product = current.products[position(current)]; // undefined -> category is complete

  // complete categories are skipped
  const list = data.categories.filter((item) => item === current || hasCards(item));
  const index = list.indexOf(current);
  const previous = list[index - 1]; // undefined -> current is the first one
  const next = list[index + 1]; // undefined -> current is the last one

  const skip = () => swipe(current.category.id);
  const addAndSwipe = () => {
    add(product);
    swipe(current.category.id);
  };

  return (
    <View>
      <Text>{current.category.name}</Text>
      {product ? (
        <View>
          <Text>{product.aisle_name}</Text>
          <Text>{product.name}</Text>
          <Text>${product.price.toFixed(2)}</Text>
          <Button title="Skip" onPress={skip} />
          <Button title="Add" onPress={addAndSwipe} />
        </View>
      ) : (
        <Text>Category complete</Text>
      )}
      {next ? (
        <Button title={`Next: ${next.category.name}`} onPress={() => goTo(next.category.id)} />
      ) : (
        <Button title="Next: Finish" onPress={() => goTo("finish")} />
      )}
      {previous && (
        <Button title={`Previous: ${previous.category.name}`} onPress={() => goTo(previous.category.id)} />
      )}
    </View>
  );
}
