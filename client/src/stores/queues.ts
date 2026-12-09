import { defineStore } from "pinia"
import { ref } from "vue"
import { apolloClient } from "@/api"
import { QueuesDocument, type QueueFieldsFragment } from "@/graphql/queries/queues/queues.generated"
import {
  CreateQueueDocument,
  type CreateQueueMutation,
} from "@/graphql/mutations/queues/create-queue.generated"
import { UpdateQueueDocument } from "@/graphql/mutations/queues/update-queue.generated"
import { DeleteQueueDocument } from "@/graphql/mutations/queues/delete-queue.generated"
import { JoinQueueDocument } from "@/graphql/mutations/queues/join-queue.generated"
import { LeaveQueueDocument } from "@/graphql/mutations/queues/leave-queue.generated"
import { MoveQueueMemberDocument } from "@/graphql/mutations/queues/move-queue-member.generated"

type QueueResult = CreateQueueMutation["createQueue"] | undefined

export const useQueueStore = defineStore("queues", () => {
  const queuesByGroup = ref<Record<number, QueueFieldsFragment[]>>({})

  async function fetchQueues(universityGroupId: number) {
    const { data } = await apolloClient.query({
      query: QueuesDocument,
      variables: { universityGroupId },
      fetchPolicy: "network-only",
    })

    queuesByGroup.value = { ...queuesByGroup.value, [universityGroupId]: data.queues }
  }

  function handleUpsertQueue(queue: QueueFieldsFragment) {
    const current = queuesByGroup.value[queue.universityGroupId]
    if (current === undefined) {
      return
    }

    const index = current.findIndex((item) => item.id === queue.id)
    const queues =
      index === -1 ? [...current, queue] : current.map((item, i) => (i === index ? queue : item))

    queuesByGroup.value = { ...queuesByGroup.value, [queue.universityGroupId]: queues }
  }

  function handleDeleteQueue(queue: { id: number; universityGroupId: number }) {
    const current = queuesByGroup.value[queue.universityGroupId]
    if (current === undefined) {
      return
    }

    queuesByGroup.value = {
      ...queuesByGroup.value,
      [queue.universityGroupId]: current.filter((item) => item.id !== queue.id),
    }
  }

  function applyResult(result: QueueResult, fallback: string): QueueFieldsFragment {
    if (result?.__typename !== "Queue") {
      throw new Error(result?.message ?? fallback)
    }

    return result
  }

  async function createQueue(universityGroupId: number, title: string) {
    const { data } = await apolloClient.mutate({
      mutation: CreateQueueDocument,
      variables: { universityGroupId, title },
    })

    handleUpsertQueue(applyResult(data?.createQueue, "Failed to create queue"))
  }

  async function updateQueue(queueId: number, title: string) {
    const { data } = await apolloClient.mutate({
      mutation: UpdateQueueDocument,
      variables: { queueId, title },
    })

    handleUpsertQueue(applyResult(data?.updateQueue, "Failed to update queue"))
  }

  async function deleteQueue(queueId: number) {
    const { data } = await apolloClient.mutate({
      mutation: DeleteQueueDocument,
      variables: { queueId },
    })

    handleDeleteQueue(applyResult(data?.deleteQueue, "Failed to delete queue"))
  }

  async function joinQueue(queueId: number) {
    const { data } = await apolloClient.mutate({
      mutation: JoinQueueDocument,
      variables: { queueId },
    })

    handleUpsertQueue(applyResult(data?.joinQueue, "Failed to join queue"))
  }

  async function leaveQueue(queueId: number) {
    const { data } = await apolloClient.mutate({
      mutation: LeaveQueueDocument,
      variables: { queueId },
    })

    handleUpsertQueue(applyResult(data?.leaveQueue, "Failed to leave queue"))
  }

  async function moveMember(queueId: number, userId: number, position: number) {
    const { data } = await apolloClient.mutate({
      mutation: MoveQueueMemberDocument,
      variables: { queueId, userId, position },
    })

    handleUpsertQueue(applyResult(data?.moveQueueMember, "Failed to move queue member"))
  }

  return {
    queuesByGroup,
    fetchQueues,
    createQueue,
    updateQueue,
    deleteQueue,
    joinQueue,
    leaveQueue,
    moveMember,
    handleUpsertQueue,
    handleDeleteQueue,
  }
})
