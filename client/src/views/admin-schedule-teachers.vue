<script setup lang="ts">
import ScheduleTeacherSelect from "@/components/schedule-teacher-select.vue"
import { useScheduleTeachersQuery } from "@/graphql/queries/schedule/admin.generated"
import { useScheduleTeacherLinkMutation } from "@/graphql/mutations/schedule/import.generated"
import { notify } from "@/lib/notify"

const { result, error, refetch, loading } = useScheduleTeachersQuery({
  fetchPolicy: "no-cache",
  notifyOnNetworkStatusChange: true,
})
const { mutate: link, loading: saving } = useScheduleTeacherLinkMutation()

async function changeLink(id: number | null, userId: number | null) {
  if (id === null) return
  try {
    await link({ id, userId })
    notify.success("Привязка сохранена")
  } catch (error) {
    notify.error(error instanceof Error ? error.message : "Не удалось изменить привязку")
  } finally {
    await refetch()?.catch(() => notify.error("Не удалось обновить список преподавателей"))
  }
}
</script>

<template>
  <p v-if="error">
    Не удалось загрузить преподавателей.
    <button class="underline" @click="refetch()">Повторить</button>
  </p>
  <p v-else-if="!result">Загрузка…</p>
  <fieldset
    v-else
    :disabled="saving || loading"
    class="glass hairline min-w-0 space-y-3 rounded-card p-4 shadow-card sm:p-6"
  >
    <h2 class="text-lg font-semibold">Преподаватели · {{ result.scheduleTeachers.length }}</h2>
    <p v-if="!result.scheduleTeachers.length" class="text-sm text-second">
      Подписи преподавателей появятся после импорта расписания.
    </p>
    <p v-else class="text-sm text-second">
      Выбор сохраняется сразу для всех занятий с этой подписью. Чтобы снять привязку, выберите «Без
      аккаунта».
    </p>
    <ScheduleTeacherSelect
      v-for="teacher in result.scheduleTeachers"
      :key="teacher.id ?? teacher.name"
      :teacher="teacher"
      :accounts="result.scheduleTeacherAccounts"
      @select="changeLink(teacher.id, $event)"
    />
  </fieldset>
</template>
