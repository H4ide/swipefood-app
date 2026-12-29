import { useInfiniteQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Button, FlatList, Modal, Pressable, Text, TextInput, View } from "react-native";
import { getUsers } from "@/api/requests";
import { useUser } from "@/store/user";

// Panel from the bottom, opened by "Switch user"
export function ChooseUser({ onClose }: { onClose: () => void }) {
  const [text, setText] = useState("");
  const setUserId = useUser((state) => state.setUserId);

  const choose = (id: number) => {
    setUserId(id);
    onClose();
  };

  return (
    <Modal transparent animationType="slide" onRequestClose={onClose}>
      <Pressable style={{ flex: 1 }} onPress={onClose} />
      <View style={{ height: "70%", backgroundColor: "white" }}>
        <Text>Choose a user</Text>
        <TextInput value={text} onChangeText={setText} placeholder="Search by ID" keyboardType="numeric" />
        {text === "" || Number(text) > 0 ? <Users query={text} onChoose={choose} /> : <Text>Nothing found</Text>}
      </View>
    </Modal>
  );
}

// Empty query: RECENT and ALL, otherwise only found users
function Users({ query, onChoose }: { query: string; onChoose: (id: number) => void }) {
  const recent = useUser((state) => state.recent);
  const { data, isPending, error, fetchNextPage, hasNextPage, isFetching } = useInfiniteQuery({
    queryKey: ["users", query],
    queryFn: ({ pageParam }) => getUsers(query, pageParam),
    initialPageParam: 0,
    getNextPageParam: (last) => {
      const next = last.offset + last.limit;
      return next < last.total ? next : undefined;
    },
  });

  if (isPending) return <Text>Loading...</Text>;
  if (error) return <Text>An error has occurred: {error.message}</Text>;
  const users = data.pages.flatMap((page) => page.items);
  if (users.length === 0) return <Text>Nothing found</Text>;

  return (
    <FlatList
      ListHeaderComponent={
        query === "" ? (
          <View>
            <Text>RECENT</Text>
            {recent.map((id) => (
              <Button key={id} title={`User #${id}`} onPress={() => onChoose(id)} />
            ))}
            <Text>ALL</Text>
          </View>
        ) : undefined
      }
      data={query === "" ? users.filter((user) => !recent.includes(user.id)) : users}
      keyExtractor={(user) => String(user.id)}
      renderItem={({ item }) => <Button title={`User #${item.id}`} onPress={() => onChoose(item.id)} />}
      onEndReached={() => {
        if (hasNextPage && !isFetching) fetchNextPage();
      }}
    />
  );
}
