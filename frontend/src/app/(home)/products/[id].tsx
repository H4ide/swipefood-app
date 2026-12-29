import { useQuery } from "@tanstack/react-query";
import { useLocalSearchParams } from "expo-router";
import { Text, View } from "react-native";
import { getProduct} from "@/api/requests";
import {SetQuantity} from "@/components/SetQuantity"

export default function ProductPage() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { data, isPending, error } = useQuery({
    queryKey: ["products", id],
    queryFn: () => getProduct(id),
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;

  return (
    <View>
      <Text>{data.name}</Text>
      <Text>{data.category_name}</Text>
      <Text>{data.aisle_name}</Text>
      <Text>${data.price.toFixed(2)}</Text>
      <SetQuantity product={data} />
    </View>
  );
}
