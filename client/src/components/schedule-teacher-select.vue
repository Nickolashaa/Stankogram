<script setup lang="ts">
import { computed } from "vue"
import SearchSelect from "@/components/search-select.vue"
import type {
  ScheduleTeacherFieldsFragment,
  ScheduleAccountFieldsFragment,
} from "@/graphql/queries/schedule/admin.generated"

const props = defineProps<{
  teacher: ScheduleTeacherFieldsFragment
  accounts: ScheduleAccountFieldsFragment[]
}>()
const emit = defineEmits<{ select: [value: number | null] }>()
const candidates = computed(() =>
  props.accounts.filter((a) => props.teacher.candidates.includes(a.id)),
)
const options = computed(() =>
  [
    ...candidates.value,
    ...props.accounts.filter((a) => !props.teacher.candidates.includes(a.id)),
  ].map((account) => ({
    value: String(account.id),
    label: account.name + " · " + account.email,
    hint: props.teacher.candidates.includes(account.id) ? "Возможное совпадение" : undefined,
  })),
)
</script>

<template>
  <div class="grid items-center gap-2 py-3 text-sm sm:grid-cols-[minmax(10rem,1fr)_2fr]">
    <span class="min-w-0 font-medium [overflow-wrap:anywhere]">
      {{ teacher.name }}
      <span class="mt-0.5 block text-[13px] leading-snug text-accent">{{ teacher.subject }}</span>
      <small v-if="candidates.length && !teacher.userId" class="block text-accent">{{
        candidates.length === 1
          ? "Возможное совпадение — " + candidates[0]?.name
          : "Совпадений — " + candidates.length
      }}</small>
    </span>
    <div class="min-w-0">
      <SearchSelect
        :model-value="String(teacher.userId ?? '')"
        :options="options"
        :label="'Аккаунт — ' + teacher.name + ' · ' + teacher.subject"
        placeholder="ФИО или email…"
        empty-label="Без аккаунта"
        @update:model-value="emit('select', Number($event))"
      />
      <button
        v-if="teacher.userId !== null"
        type="button"
        class="focus-ring mt-2 cursor-pointer text-sm text-accent hover:underline"
        @click="emit('select', null)"
      >
        Снять привязку
      </button>
    </div>
  </div>
</template>
