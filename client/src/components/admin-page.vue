<script setup lang="ts">
import { ref } from "vue"
import { useInfiniteScroll } from "@vueuse/core"

const props = defineProps<{
  title: string
  total?: number
  fill?: boolean
  canLoadMore?: boolean
  loadMore?: () => Promise<void>
}>()

const scrollContainer = ref<HTMLElement | null>(null)

const infiniteScroll = useInfiniteScroll(
  scrollContainer,
  async () => {
    await props.loadMore?.()
  },
  {
    distance: 200,
    canLoadMore: () => props.canLoadMore === true,
  },
)
</script>

<template>
  <div
    ref="scrollContainer"
    class="h-full min-h-0 min-w-0 px-[clamp(1rem,4cqw,3.5rem)] py-[clamp(1rem,4dvh,2.5rem)]"
    :class="fill ? 'overflow-hidden' : 'overflow-y-auto'"
  >
    <div
      class="flex animate-appear flex-col gap-6 @container/admin"
      :class="fill ? 'h-full min-h-0' : ''"
    >
      <div class="flex shrink-0 flex-wrap items-center justify-between gap-3">
        <div class="flex flex-col gap-0.5">
          <h1 class="m-0 text-2xl font-semibold tracking-tight text-main @xl/admin:text-3xl">
            {{ title }}
          </h1>
          <span v-if="total !== undefined" class="text-sm text-second">Всего: {{ total }}</span>
        </div>

        <div
          v-if="$slots.actions"
          class="flex w-full max-w-full flex-col gap-2 @2xl/admin:w-auto @2xl/admin:flex-row @2xl/admin:items-center"
        >
          <slot name="actions" />
        </div>
      </div>

      <div class="flex flex-col gap-4" :class="fill ? 'min-h-0 flex-1' : ''">
        <slot />
      </div>

      <Transition name="fade">
        <span
          v-if="infiniteScroll.isLoading.value"
          class="shrink-0 text-center text-sm text-second"
        >
          Загрузка...
        </span>
      </Transition>
    </div>
  </div>
</template>
