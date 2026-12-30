<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useUserStore } from "@/stores/users"
import { useAuthStore } from "@/stores/auth"
import { useChatStore, universityChatErrorText } from "@/stores/chats"
import { notify } from "@/lib/notify"
import { fullName, initials } from "@/lib/format"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import Input from "@/components/input.vue"
import Button from "@/components/button.vue"
import NavIcon from "@/components/nav-icon.vue"
import Avatar from "@/components/avatar.vue"

const SEARCH_PAGE_SIZE = 20

const props = defineProps<{
  open: boolean
  university?: boolean
}>()

const emit = defineEmits<{
  close: []
  created: [chatId: number]
}>()

const userStore = useUserStore()
const authStore = useAuthStore()
const chatStore = useChatStore()
const { users } = storeToRefs(userStore)
const { user: currentUser } = storeToRefs(authStore)

const title = ref("")
const groupName = ref("")
const searchQuery = ref("")
const selectedUsers = ref<UserFieldsFragment[]>([])
const submitting = ref(false)

watch(
  () => props.open,
  (isOpen) => {
    if (!isOpen) {
      return
    }
    title.value = ""
    groupName.value = ""
    searchQuery.value = ""
    selectedUsers.value = []
    users.value = []
  },
)

watch(searchQuery, async (value) => {
  const trimmed = value.trim()
  if (trimmed === "") {
    users.value = []
    return
  }
  await userStore.fetchUsers({ searchQuery: trimmed }, SEARCH_PAGE_SIZE, 0)
})

const searchResults = computed(() =>
  users.value.filter((user) => user.id !== currentUser.value?.id && !isSelected(user)),
)

const canSubmit = computed(
  () =>
    !submitting.value &&
    (props.university ? groupName.value.trim() !== "" : title.value.trim() !== ""),
)

function isSelected(user: UserFieldsFragment) {
  return selectedUsers.value.some((item) => item.id === user.id)
}

function selectUser(user: UserFieldsFragment) {
  selectedUsers.value = [...selectedUsers.value, user]
}

function unselectUser(user: UserFieldsFragment) {
  selectedUsers.value = selectedUsers.value.filter((item) => item.id !== user.id)
}

function handleClose() {
  emit("close")
}

async function handleSubmit() {
  if (!canSubmit.value) {
    return
  }

  submitting.value = true
  const participantIds = selectedUsers.value.map((user) => user.id)
  try {
    if (props.university) {
      const trimmedGroupName = groupName.value.trim()
      const chatId = await chatStore.createUniversityChat(
        title.value.trim() || trimmedGroupName,
        trimmedGroupName,
      )
      notify.success("Группа и учебный чат созданы")
      emit("created", chatId)
    } else {
      const chatId = await chatStore.createGroupChat(title.value.trim(), participantIds)
      notify.success("Групповой чат создан")
      emit("created", chatId)
    }
  } catch (error) {
    notify.error(
      universityChatErrorText(error) ??
        (props.university
          ? "Не удалось создать учебную группу"
          : "Не удалось создать групповой чат"),
    )
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-50 flex animate-appear items-start justify-center bg-black/45 p-4 backdrop-blur-sm sm:items-center"
      @click.self="handleClose"
    >
      <form
        class="glass-strong hairline shadow-float flex max-h-[calc(100dvh-2rem)] w-full max-w-md animate-pop flex-col gap-5 overflow-y-auto rounded-card p-5 sm:max-h-[85vh] sm:p-8"
        @submit.prevent="handleSubmit"
      >
        <div class="flex items-center justify-between gap-4">
          <h2 class="m-0 text-xl font-semibold tracking-tight text-main">
            {{ university ? "Новая группа и учебный чат" : "Групповой чат" }}
          </h2>
          <button
            type="button"
            class="press flex h-9 w-9 shrink-0 cursor-pointer items-center justify-center rounded-full text-second hover:bg-main/6 hover:text-main"
            aria-label="Закрыть"
            @click="handleClose"
          >
            <NavIcon name="cancel" />
          </button>
        </div>

        <template v-if="university">
          <Input v-model="groupName" placeholder="Название группы, например ИДБ-23-16" />
          <Input v-model="title" placeholder="Название чата (по умолчанию как у группы)" />
        </template>
        <Input v-else v-model="title" placeholder="Название группы" />

        <span v-if="university" class="text-sm text-second">
          Назначьте группу на вкладке «Пользователи → Студенты». Студент войдёт в чат автоматически.
        </span>

        <div v-else class="flex shrink-0 flex-col gap-3">
          <span class="text-xs font-semibold tracking-wider text-second uppercase">
            Участники{{ selectedUsers.length > 0 ? ` (${selectedUsers.length})` : "" }}
          </span>

          <div v-if="selectedUsers.length > 0" class="flex flex-wrap gap-2">
            <span
              v-for="user in selectedUsers"
              :key="user.id"
              class="flex min-w-0 max-w-full items-center gap-1.5 rounded-full bg-accent/12 py-1 pr-1.5 pl-1 text-sm text-main ring-1 ring-accent/20 ring-inset"
            >
              <span
                class="accent-surface flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold text-bg"
              >
                {{ initials(user) }}
              </span>
              <span class="truncate">{{ fullName(user) }}</span>
              <button
                type="button"
                class="press flex h-5 w-5 shrink-0 cursor-pointer items-center justify-center rounded-full text-accent/70 hover:bg-accent/25 hover:text-accent"
                aria-label="Убрать участника"
                @click="unselectUser(user)"
              >
                ×
              </button>
            </span>
          </div>

          <Input v-model="searchQuery" placeholder="Найти участников..." />

          <div
            v-if="searchQuery.trim() !== ''"
            class="hairline glass-field flex max-h-48 flex-col overflow-y-auto rounded-card"
          >
            <button
              v-for="user in searchResults"
              :key="user.id"
              type="button"
              class="press flex w-full shrink-0 cursor-pointer items-center gap-3 px-3 py-2.5 text-left hover:bg-main/5"
              @click="selectUser(user)"
            >
              <Avatar
                :label="initials(user)"
                :src="user.avatarUrl"
                :name="fullName(user)"
                size="sm"
              />
              <span class="flex flex-col gap-0.5 overflow-hidden">
                <span class="truncate text-[15px] font-medium text-main">{{ fullName(user) }}</span>
                <span class="truncate text-xs text-second">{{ user.email }}</span>
              </span>
            </button>

            <div
              v-if="searchResults.length === 0"
              class="px-3 py-5 text-center text-sm text-second"
            >
              Никого не найдено
            </div>
          </div>
        </div>

        <div class="mt-1 flex flex-col min-[420px]:flex-row gap-2">
          <Button
            type="button"
            variant="ghost"
            class="flex-1"
            icon="cancel"
            :short-mode="false"
            @click="handleClose"
          >
            Отмена
          </Button>
          <Button
            type="submit"
            class="flex-[2]"
            icon="plus"
            :short-mode="false"
            :disabled="!canSubmit"
          >
            Создать
          </Button>
        </div>
      </form>
    </div>
  </Teleport>
</template>
