<script setup lang="ts">
import NavIcon, { type IconName } from "@/components/nav-icon.vue"

defineProps<{
  label: string
  value: string
  hint?: string
  icon: IconName
}>()
</script>

<template>
  <div
    class="glass hairline shadow-card flex min-w-0 flex-col gap-3 @container/tile rounded-card p-4 wrap-anywhere"
  >
    <div class="flex items-center gap-2 text-second">
      <span
        class="chip-idle hidden h-8 w-8 shrink-0 items-center justify-center rounded-input @min-[13rem]/tile:flex"
      >
        <NavIcon :name="icon" :size="16" />
      </span>
      <span class="min-w-0 text-xs leading-tight font-semibold tracking-wider uppercase">{{
        label
      }}</span>
    </div>
    <span
      class="text-2xl @min-[13rem]/tile:text-3xl font-semibold tracking-tight text-main tabular-nums"
      >{{ value }}</span
    >
    <span v-if="hint" class="text-sm text-second">{{ hint }}</span>
  </div>
</template>
