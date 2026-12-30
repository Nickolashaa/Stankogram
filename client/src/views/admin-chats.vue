<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { useRoute, useRouter } from "vue-router"
import { storeToRefs } from "pinia"
import { useChatStore, universityChatErrorText, type ChatSummary } from "@/stores/chats"
import { EChatType } from "@/graphql/base-types"
import { notify } from "@/lib/notify"
import AdminPage from "@/components/admin-page.vue"
import AdminChatsTable from "@/components/admin-chats-table.vue"
import AddParticipantsDialog from "@/components/add-participants-dialog.vue"
import ChatMetaPanel from "@/components/chat-meta-panel.vue"
import CreateGroupChatDialog from "@/components/create-group-chat-dialog.vue"
import Modal from "@/components/modal.vue"
import Input from "@/components/input.vue"
import Button from "@/components/button.vue"

const PAGE_SIZE = 20

const props = withDefaults(defineProps<{ type?: EChatType }>(), {
  type: EChatType.Public,
})

const route = useRoute()
const router = useRouter()

const chatStore = useChatStore()
const { adminChats, adminTotalCount } = storeToRefs(chatStore)

const isUniversity = computed(() => props.type === EChatType.University)
const basePath = computed(() => (isUniversity.value ? "/admin/groups" : "/admin/chats"))

const searchQuery = ref("")
const loading = ref(false)

const filters = computed(() => ({
  type: props.type,
  searchQuery: searchQuery.value.trim() === "" ? undefined : searchQuery.value.trim(),
}))

async function fetchChats() {
  loading.value = true
  try {
    await chatStore.fetchAdminChats(filters.value, PAGE_SIZE, 0)
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  await chatStore.fetchAdminChats(filters.value, PAGE_SIZE, adminChats.value.length, {
    append: true,
  })
}

const canLoadMore = computed(
  () => !loading.value && adminChats.value.length < adminTotalCount.value,
)

watch(filters, fetchChats, { immediate: true })

const activeChatId = computed(() => {
  const raw = route.params.chatId
  const id = Number(Array.isArray(raw) ? raw[0] : raw)
  return Number.isInteger(id) && id > 0 ? id : null
})

const activeChat = computed(
  () => adminChats.value.find((chat) => chat.id === activeChatId.value) ?? null,
)

function openChat(chat: ChatSummary) {
  router.push(`${basePath.value}/${chat.id}`)
}

function closeChat() {
  router.push(basePath.value)
}

const createOpen = ref(false)

function handleCreated(chatId: number) {
  createOpen.value = false
  router.push(`${basePath.value}/${chatId}`)
}

const addParticipantsChat = ref<ChatSummary | null>(null)

async function renameGroup(chat: ChatSummary) {
  const universityGroup = chat.universityGroup
  if (universityGroup === null || universityGroup === undefined) {
    return
  }

  const value = window.prompt("Новое название группы", universityGroup.title)?.trim()
  if (value === undefined || value === "" || value === universityGroup.title) {
    return
  }

  try {
    await chatStore.updateUniversityGroup(universityGroup.id, value)
    notify.success("Название группы обновлено")
  } catch (error) {
    notify.error(universityChatErrorText(error) ?? "Не удалось обновить название группы")
  }
}

async function deleteChat(chat: ChatSummary) {
  const message = isUniversity.value
    ? `Удалить учебную группу «${chat.universityGroup?.title ?? chat.title}»?\n\n` +
      "Будут безвозвратно удалены чат группы со всеми сообщениями и файлами, а также очереди. " +
      "Студенты останутся в системе, но без учебной группы."
    : `Удалить чат «${chat.title}»?\n\n` + "Все сообщения и файлы чата будут удалены безвозвратно."

  if (!window.confirm(message)) {
    return
  }

  try {
    await chatStore.deleteChat(chat.id)
  } catch {
    notify.error(isUniversity.value ? "Не удалось удалить группу" : "Не удалось удалить чат")
    return
  }

  notify.success(isUniversity.value ? "Учебная группа удалена" : "Чат удалён")
  if (activeChatId.value === chat.id) {
    closeChat()
  }
}
</script>

<template>
  <AdminPage
    :title="isUniversity ? 'Учебные чаты' : 'Групповые чаты'"
    :total="adminTotalCount"
    :can-load-more="canLoadMore"
    :load-more="loadMore"
  >
    <template v-if="isUniversity" #actions>
      <Button
        icon="plus"
        :short-mode="false"
        class="w-full @xl/admin:w-auto"
        @click="createOpen = true"
      >
        Создать группу
      </Button>
    </template>

    <div class="flex flex-col gap-1">
      <label class="text-xs font-semibold tracking-wider text-second uppercase">Поиск</label>
      <Input
        v-model="searchQuery"
        :placeholder="isUniversity ? 'Группа, название чата, студент...' : 'Название, участник...'"
      />
    </div>

    <AdminChatsTable
      :chats="adminChats"
      :type="type"
      @open="openChat"
      @add-participants="addParticipantsChat = $event"
      @rename-group="renameGroup"
      @delete="deleteChat"
    />

    <Modal :open="activeChat !== null" @close="closeChat">
      <ChatMetaPanel
        v-if="activeChat"
        :key="activeChat.id"
        :chat="activeChat"
        manage
        variant="dialog"
        @close="closeChat"
        @delete="deleteChat(activeChat)"
      />
    </Modal>

    <AddParticipantsDialog
      :open="addParticipantsChat !== null"
      :chat-id="addParticipantsChat?.id ?? 0"
      :existing-user-ids="
        addParticipantsChat?.participants.map((participant) => participant.user.id) ?? []
      "
      @close="addParticipantsChat = null"
      @added="addParticipantsChat = null"
    />

    <CreateGroupChatDialog
      v-if="isUniversity"
      :open="createOpen"
      university
      @close="createOpen = false"
      @created="handleCreated"
    />
  </AdminPage>
</template>
