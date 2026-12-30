<script setup lang="ts">
import Input from "@/components/input.vue"

defineProps<{
  columns: string[]
  placeholder: string
  total: number
  loading: boolean
  failed: boolean
  emptyText: string
  stackOnNarrow?: boolean
}>()
defineEmits<{ retry: [] }>()
const searchQuery = defineModel<string>({ required: true })
</script>

<template>
  <div class="flex flex-col gap-1">
    <div class="flex items-center justify-between">
      <label
        for="schedule-search"
        class="text-xs font-semibold tracking-wider text-second uppercase"
        >Поиск</label
      >
      <span v-if="!failed" class="text-sm text-second" aria-live="polite">{{
        loading ? "Загрузка…" : `Всего: ${total}`
      }}</span>
    </div>
    <Input id="schedule-search" v-model="searchQuery" type="search" :placeholder="placeholder" />
    <slot name="filters" />
  </div>
  <div class="glass hairline shadow-card @container rounded-card">
    <table
      class="w-full border-collapse text-left text-[15px]"
      :class="{ '@max-xl:block @max-xl:[&>tbody]:block': stackOnNarrow && !failed && total > 0 }"
      :aria-busy="loading"
    >
      <thead :class="{ '@max-xl:sr-only': stackOnNarrow }">
        <tr class="hairline-b text-xs font-semibold tracking-wider text-second uppercase">
          <th v-for="column in columns" :key="column" scope="col" class="px-5 py-3 font-medium">
            {{ column }}
          </th>
        </tr>
      </thead>
      <tbody class="wrap-anywhere">
        <tr v-if="failed || total === 0">
          <td :colspan="columns.length" class="px-5 py-8 text-center text-sm text-second">
            <template v-if="failed"
              >Не удалось загрузить данные.
              <button class="underline" @click="$emit('retry')">Повторить</button></template
            >
            <template v-else>{{ loading ? "Загрузка…" : emptyText }}</template>
          </td>
        </tr>
        <slot v-else />
      </tbody>
    </table>
  </div>
</template>
