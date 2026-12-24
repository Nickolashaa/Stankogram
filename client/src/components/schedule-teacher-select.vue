<script setup lang="ts">
import { computed } from "vue"
import type { ScheduleTeacherDirectoryFragment } from "@/graphql/queries/schedule/admin.generated"

const props = defineProps<{
  teacher: ScheduleTeacherDirectoryFragment["scheduleTeachers"][number]
  accounts: ScheduleTeacherDirectoryFragment["scheduleTeacherAccounts"]
}>()
const emit = defineEmits<{ select: [value: number | null] }>()
const candidates = computed(() =>
  props.accounts.filter((a) => props.teacher.candidates.includes(a.id)),
)
function select(event: Event) {
  const value = (event.target as HTMLSelectElement).value
  emit("select", value ? Number(value) : null)
}
</script>

<template>
  <label class="grid items-center gap-2 py-3 text-sm sm:grid-cols-[minmax(10rem,1fr)_2fr]">
    <span class="break-words font-medium"
      >{{ teacher.name }}
      <small v-if="candidates.length && !teacher.userId" class="block text-accent">{{
        candidates.length === 1
          ? "Возможное совпадение — " + candidates[0]?.name
          : "Совпадений — " + candidates.length
      }}</small></span
    >
    <select
      :value="teacher.userId ?? ''"
      class="hairline min-w-0 rounded-input bg-bg p-3"
      @change="select"
    >
      <option value="">Без аккаунта</option>
      <optgroup v-if="candidates.length" label="Возможные совпадения">
        <option v-for="a in candidates" :key="a.id" :value="a.id">
          {{ a.name }} · {{ a.email }}
        </option>
      </optgroup>
      <optgroup label="Другие преподаватели">
        <option
          v-for="a in accounts.filter((a) => !teacher.candidates.includes(a.id))"
          :key="a.id"
          :value="a.id"
        >
          {{ a.name }} · {{ a.email }}
        </option>
      </optgroup>
    </select>
  </label>
</template>
