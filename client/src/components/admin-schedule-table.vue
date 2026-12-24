<script setup lang="ts">
import Input from "@/components/input.vue"

defineProps<{
  columns: string[]
  placeholder: string
  total: number
  loading: boolean
  failed: boolean
  emptyText: string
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
  </div>
  <div class="glass hairline shadow-card overflow-x-auto rounded-card">
    <table class="w-full border-collapse text-left text-[15px]" :aria-busy="loading">
      <thead>
        <tr class="hairline-b text-xs font-semibold tracking-wider text-second uppercase">
          <th v-for="column in columns" :key="column" scope="col" class="px-5 py-3 font-medium">
            {{ column }}
          </th>
        </tr>
      </thead>
      <tbody>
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
