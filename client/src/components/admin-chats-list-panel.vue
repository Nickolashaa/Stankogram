<script setup lang="ts">
import { ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useInfiniteScroll } from "@vueuse/core"
import { useChatStore } from "@/stores/chats"
import { pinForLeave } from "@/lib/transition"
import { EChatType } from "@/graphql/base-types"

const PAGE_SIZE = 30

const props = defineProps<{
  type: EChatType
  activeChatId: number | null
  mobileHidden?: boolean
}>()

const emit = defineEmits<{
  select: [chatId: number]
}>()

const chatStore = useChatStore()
const { adminChats, adminTotalCount } = storeToRefs(chatStore)

const scrollContainer = ref<HTMLElement | null>(null)

watch(
  () => props.type,
  (type) => {
    chatStore.fetchAdminChats({ type }, PAGE_SIZE, 0)
  },
  { immediate: true },
)

const infiniteScroll = useInfiniteScroll(
  scrollContainer,
  async () => {
    await chatStore.fetchAdminChats({ type: props.type }, PAGE_SIZE, adminChats.value.length, {
      append: true,
    })
  },
  {
    distance: 100,
    canLoadMore: () => adminChats.value.length < adminTotalCount.value,
  },
)
</script>

<template>
  <div
    class="glass hairline shadow-card h-full w-full shrink-0 flex-col overflow-hidden rounded-card xl:flex xl:w-84"
    :class="mobileHidden ? 'hidden' : 'flex'"
  >
    <div ref="scrollContainer" class="relative flex flex-1 flex-col gap-1 overflow-y-auto p-2.5">
      <TransitionGroup name="row" @before-leave="pinForLeave">
        <button
          v-for="chat in adminChats"
          :key="chat.id"
          type="button"
          class="press flex w-full cursor-pointer flex-col gap-1 rounded-card px-3.5 py-3 text-left"
          :class="chat.id === activeChatId ? 'pill-active' : 'pill-idle'"
          @click="emit('select', chat.id)"
        >
          <span class="truncate text-[15px] font-medium text-main">
            {{ chat.universityGroupName ?? chat.title }}
          </span>
          <span class="truncate text-xs text-second">
            <template v-if="chat.universityGroupName !== null">{{ chat.title }} · </template>
            Участников: {{ chat.participants.length }}
          </span>
        </button>
      </TransitionGroup>

      <div v-if="adminChats.length === 0" class="px-5 py-8 text-center text-sm text-second">
        {{ type === EChatType.University ? "Учебных групп пока нет" : "Групповых чатов пока нет" }}
      </div>

      <Transition name="fade">
        <div v-if="infiniteScroll.isLoading.value" class="py-4 text-center text-sm text-second">
          Загрузка...
        </div>
      </Transition>
    </div>
  </div>
</template>
