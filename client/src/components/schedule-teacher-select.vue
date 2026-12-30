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
  <div class="@container/teacher">
    <div
      class="grid grid-cols-1 items-center gap-2 py-3 text-sm @md/teacher:grid-cols-[minmax(10rem,1fr)_minmax(0,2fr)]"
    >
      <span class="min-w-0 font-medium [overflow-wrap:anywhere]">
        {{ teacher.name }}
        <span class="mt-0.5 block text-[13px] leading-snug text-accent">{{ teacher.subject }}</span>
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
      <div
        v-if="teacher.userId === null && candidates.length"
        class="min-w-0 @md/teacher:col-span-2"
      >
        <p class="mb-1 text-[13px] font-medium text-accent">
          {{ candidates.length === 1 ? "Возможное совпадение" : "Возможные совпадения" }}
        </p>
        <div class="grid max-h-44 gap-1 overflow-y-auto overscroll-contain">
          <button
            v-for="account in candidates"
            :key="account.id"
            type="button"
            class="focus-ring flex min-w-0 cursor-pointer items-center justify-between gap-2 rounded-input bg-accent/5 px-3 py-2 text-left text-main hover:bg-accent/10"
            @click="emit('select', account.id)"
          >
            <span class="min-w-0 [overflow-wrap:anywhere]">
              {{ account.name }}
              <span class="block text-[13px] text-second">{{ account.email }}</span>
            </span>
            <span class="font-medium text-accent">Привязать</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
