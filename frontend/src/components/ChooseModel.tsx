import { Button, Modal, Pressable, Text, View } from "react-native";
import { RecModel } from "@/api/types";
import { useUser } from "@/store/user";

// Panel from the bottom, opened by the model button in Swipe
export function ChooseModel({ models, current, onClose }: { models: RecModel[]; current: RecModel; onClose: () => void }) {
  const setModelId = useUser((state) => state.setModelId);

  const choose = (id: string) => {
    setModelId(id);
    onClose();
  };

  return (
    <Modal transparent animationType="slide" onRequestClose={onClose}>
      <Pressable style={{ flex: 1 }} onPress={onClose} />
      <View style={{ backgroundColor: "white" }}>
        <Text>Recommendation model</Text>
        <Text>Current: {current.name}</Text>
        {models.map((model) => (
          <View key={model.id}>
            <Button title={model.name} onPress={() => choose(model.id)} />
            <Text>{model.description}</Text>
          </View>
        ))}
      </View>
    </Modal>
  );
}
