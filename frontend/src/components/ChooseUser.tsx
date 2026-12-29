import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Button, Modal, Pressable, ScrollView, Text, TextInput, View } from "react-native";
import { getUsers } from "@/api/requests";
import { useUser } from "@/store/user";

// Panel from the bottom, opened by "Switch user"
export function ChooseUser({ onClose }: { onClose: () => void }) {
  const [text, setText] = useState("");

  return (
    <Modal transparent animationType="slide" onRequestClose={onClose}>
      <Pressable style={{ flex: 1 }} onPress={onClose} />
      <View style={{ height: "70%", backgroundColor: "white" }}>
        <Text>Choose a user</Text>
        <TextInput value={text} onChangeText={setText} placeholder="Search by ID" keyboardType="numeric" />
        {Number(text) > 0 && <Users query={text} onClose={onClose} />}
      </View>
    </Modal>
  );
}

function Users({ query, onClose }: { query: string; onClose: () => void }) {
  const setUserId = useUser((state) => state.setUserId);
  const { data, isPending, error } = useQuery({
    queryKey: ["users", query],
    queryFn: () => getUsers(query),
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;
  if (data.items.length === 0) return <Text>Nothing found</Text>;

  return (
    <ScrollView>
      {data.items.map((user) => (
        <Button
          key={user.id}
          title={`User #${user.id}`}
          onPress={() => {
            setUserId(user.id);
            onClose();
          }}
        />
      ))}
    </ScrollView>
  );
}
