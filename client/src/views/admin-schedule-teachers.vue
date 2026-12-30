<script setup lang="ts">
import { computed, ref } from "vue"
import AdminScheduleTable from "@/components/admin-schedule-table.vue"
import Modal from "@/components/modal.vue"
import NavIcon from "@/components/nav-icon.vue"
import ScheduleTeacherSelect from "@/components/schedule-teacher-select.vue"
import {
  type ScheduleAccountFieldsFragment,
  type ScheduleTeacherFieldsFragment,
  useScheduleTeachersQuery,
  useScheduleTeacherAccountsQuery,
} from "@/graphql/queries/schedule/admin.generated"
import { useScheduleTeacherLinkMutation } from "@/graphql/mutations/schedule/import.generated"
import { notify } from "@/lib/notify"

const searchQuery = ref("")
const onlyWithoutAccount = ref(false)
const selected = ref<ScheduleTeacherFieldsFragment>()
const { result, loading, error, refetch } = useScheduleTeachersQuery(
  () => ({
    searchQuery: searchQuery.value.trim() || undefined,
    onlyWithoutAccount: onlyWithoutAccount.value,
  }),
  { fetchPolicy: "no-cache", debounce: 200 },
)
const accounts = useScheduleTeacherAccountsQuery({ fetchPolicy: "no-cache" })
const byId = computed(
  () => new Map(accounts.result.value?.scheduleTeacherAccounts.map((a) => [a.id, a])),
)
type TeacherRow = ScheduleTeacherFieldsFragment & { suggestions: ScheduleAccountFieldsFragment[] }
const rows = computed(() => {
  const groups = new Map<number, TeacherRow[]>()
  for (const teacher of result.value?.scheduleTeachers ?? []) {
    if (teacher.id === null) continue
    const suggestions =
      teacher.userId === null
        ? teacher.candidates.map((id) => byId.value.get(id)).filter((a) => a !== undefined)
        : []
    const entries = groups.get(teacher.id)
    const row = { ...teacher, suggestions }
    if (entries) entries.push(row)
    else groups.set(teacher.id, [row])
  }
  return groups
})
const { mutate: link, loading: saving } = useScheduleTeacherLinkMutation()

function retry() {
  if (error.value) void refetch()
  if (accounts.error.value) void accounts.refetch()
}
async function changeLink(userId: number | null) {
  const id = selected.value?.id
  const subjectId = selected.value?.subjectId
  if (id == null || subjectId == null || saving.value) return
  try {
    await link({ id, subjectId, userId })
    selected.value = undefined
    notify.success("Привязка сохранена")
    await refetch()?.catch(() => notify.error("Не удалось обновить список преподавателей"))
  } catch (error) {
    notify.error(error instanceof Error ? error.message : "Не удалось изменить привязку")
  }
}
</script>

<template>
  <AdminScheduleTable
    v-model="searchQuery"
    :columns="['Подпись', 'Предмет', 'Аккаунт']"
    stack-on-narrow
    placeholder="Подпись, предмет, ФИО, email"
    :total="result?.scheduleTeachers.length ?? 0"
    :loading="loading || accounts.loading.value"
    :failed="!!error || !!accounts.error.value"
    empty-text="Преподаватели не найдены"
    @retry="retry"
  >
    <template #filters>
      <label class="mt-2 flex w-fit cursor-pointer items-center gap-2 text-sm text-main">
        <input v-model="onlyWithoutAccount" type="checkbox" class="size-4 shrink-0 accent-accent" />
        Только преподаватели без аккаунта
      </label>
    </template>
    <template v-for="[id, entries] in rows" :key="id">
      <tr
        v-for="(teacher, index) in entries"
        :key="teacher.subjectId ?? teacher.subject"
        class="group cursor-pointer transition-colors duration-150 hover:bg-main/5 @max-xl:grid @max-xl:gap-2 @max-xl:px-4 @max-xl:py-3 @xl:[&>td]:px-5 @xl:[&>td]:py-3"
        :class="
          index === entries.length - 1 ? 'hairline-b last:border-0' : 'border-b border-main/5'
        "
        @click="selected = teacher"
      >
        <th
          v-if="index === 0"
          :rowspan="entries.length"
          scope="rowgroup"
          class="text-left font-medium text-main [overflow-wrap:anywhere] @max-xl:flex @max-xl:justify-between @max-xl:gap-2 @xl:px-5 @xl:py-3"
          :class="{ 'cursor-default': entries.length > 1 }"
          @click.stop="entries.length === 1 && (selected = teacher)"
        >
          {{ teacher.name }}
          <span class="block text-[13px] font-normal text-second">#{{ id }}</span>
        </th>
        <td class="@xl:w-[36%]">
          <span
            class="inline-block rounded-lg bg-accent/10 px-2 py-1 text-[13px] leading-snug font-medium text-[color-mix(in_srgb,var(--color-accent)_70%,var(--color-main))] [overflow-wrap:anywhere]"
          >
            {{ teacher.subject }}
          </span>
        </td>
        <td class="@xl:w-[38%]">
          <button
            type="button"
            class="focus-ring flex w-full cursor-pointer items-center justify-between gap-2 text-left text-main @max-xl:text-sm"
          >
            <span class="sr-only"
              >Изменить привязку — {{ teacher.name }} · {{ teacher.subject }}.
            </span>
            <span
              v-if="teacher.userId !== null && byId.has(teacher.userId)"
              class="min-w-0 [overflow-wrap:anywhere]"
            >
              {{ byId.get(teacher.userId)?.name }}
              <span class="mt-0.5 block text-[13px] text-second">{{
                byId.get(teacher.userId)?.email
              }}</span>
            </span>
            <span v-else-if="accounts.loading.value" class="text-second">Загрузка…</span>
            <span
              v-else-if="teacher.suggestions.length === 1"
              class="min-w-0 [overflow-wrap:anywhere]"
            >
              <span class="block text-[13px] font-medium text-accent">Возможное совпадение</span>
              {{ teacher.suggestions[0]?.name }}
              <span class="block text-[13px] text-second">{{ teacher.suggestions[0]?.email }}</span>
            </span>
            <span v-else-if="teacher.suggestions.length" class="text-accent">
              Возможных совпадений — {{ teacher.suggestions.length }}
            </span>
            <span v-else class="text-second">Без аккаунта</span>
            <NavIcon name="edit" :size="15" class="shrink-0 text-second group-hover:text-accent" />
          </button>
        </td>
      </tr>
    </template>
  </AdminScheduleTable>
  <Modal :open="!!selected" @close="selected = undefined">
    <div
      v-if="selected"
      class="glass-strong hairline shadow-float flex max-h-[calc(100dvh-2rem)] overflow-y-auto [&>*]:shrink-0 w-full max-w-xl animate-pop flex-col gap-4 rounded-card p-5 sm:p-8"
    >
      <div class="flex items-center justify-between gap-2">
        <h2 class="text-xl font-semibold tracking-tight text-main">Привязка преподавателя</h2>
        <button
          type="button"
          class="press flex h-9 w-9 shrink-0 cursor-pointer items-center justify-center rounded-full text-second hover:bg-main/6 hover:text-main"
          aria-label="Закрыть"
          @click="selected = undefined"
        >
          <NavIcon name="cancel" />
        </button>
      </div>
      <p class="text-sm text-second">
        Сверьте ФИО и email перед выбором. Привязка сохранится для этого предмета во всех семестрах.
      </p>
      <fieldset :disabled="saving || accounts.loading.value" class="min-w-0">
        <ScheduleTeacherSelect
          :teacher="selected"
          :accounts="accounts.result.value?.scheduleTeacherAccounts ?? []"
          @select="changeLink"
        />
      </fieldset>
    </div>
  </Modal>
</template>
