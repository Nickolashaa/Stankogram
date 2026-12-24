<script setup lang="ts">
import { computed, ref } from "vue"
import AdminScheduleTable from "@/components/admin-schedule-table.vue"
import Modal from "@/components/modal.vue"
import NavIcon from "@/components/nav-icon.vue"
import ScheduleTeacherSelect from "@/components/schedule-teacher-select.vue"
import {
  type ScheduleTeacherFieldsFragment,
  useScheduleTeachersQuery,
  useScheduleTeacherAccountsQuery,
} from "@/graphql/queries/schedule/admin.generated"
import { useScheduleTeacherLinkMutation } from "@/graphql/mutations/schedule/import.generated"
import { notify } from "@/lib/notify"

const searchQuery = ref("")
const selected = ref<ScheduleTeacherFieldsFragment>()
const { result, loading, error, refetch } = useScheduleTeachersQuery(
  () => ({ searchQuery: searchQuery.value.trim() || undefined }),
  { fetchPolicy: "no-cache", debounce: 200 },
)
const accounts = useScheduleTeacherAccountsQuery({ fetchPolicy: "no-cache" })
const byId = computed(
  () => new Map(accounts.result.value?.scheduleTeacherAccounts.map((a) => [a.id, a])),
)
const rows = computed(
  () =>
    result.value?.scheduleTeachers.map((teacher) => ({
      teacher,
      account: teacher.userId === null ? undefined : byId.value.get(teacher.userId),
    })) ?? [],
)
const { mutate: link, loading: saving } = useScheduleTeacherLinkMutation()

function retry() {
  if (error.value) void refetch()
  if (accounts.error.value) void accounts.refetch()
}
async function changeLink(userId: number | null) {
  const id = selected.value?.id
  if (id == null || saving.value) return
  try {
    await link({ id, userId })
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
    :columns="['ID', 'Подпись', 'Аккаунт', 'Email']"
    placeholder="Подпись, ФИО, email..."
    :total="rows.length"
    :loading="loading || accounts.loading.value"
    :failed="!!error || !!accounts.error.value"
    empty-text="Преподаватели не найдены"
    @retry="retry"
  >
    <tr
      v-for="{ teacher, account } in rows"
      :key="teacher.id ?? teacher.name"
      class="hairline-b cursor-pointer transition-colors duration-150 last:border-0 hover:bg-main/5"
      @click="selected = teacher"
    >
      <td class="px-5 py-3 text-second">{{ teacher.id }}</td>
      <td class="px-5 py-3 font-medium text-main">
        <button
          type="button"
          class="focus-ring cursor-pointer text-left"
          :aria-label="'Изменить привязку — ' + teacher.name"
        >
          {{ teacher.name }}
        </button>
      </td>
      <td class="px-5 py-3 text-main">
        <template v-if="account">{{ account.name }}</template>
        <span v-else-if="teacher.userId !== null && accounts.loading.value" class="text-second"
          >Загрузка…</span
        >
        <span v-else class="text-second">Без аккаунта</span>
      </td>
      <td class="px-5 py-3 text-main">{{ account?.email ?? "—" }}</td>
    </tr>
  </AdminScheduleTable>
  <Modal :open="!!selected" @close="selected = undefined">
    <div
      v-if="selected"
      class="glass-strong hairline shadow-float flex w-full max-w-xl animate-pop flex-col gap-4 rounded-card p-5 sm:p-8"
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
        Выбор сохраняется сразу для всех занятий с этой подписью. Чтобы снять привязку, выберите
        «Без аккаунта».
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
