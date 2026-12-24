<script setup lang="ts">
import { computed, ref } from "vue"
import { apolloClient } from "@/api"
import ScheduleCalendar from "@/components/schedule-calendar.vue"
import {
  AdminGroupScheduleDocument,
  type AdminGroupScheduleQuery,
} from "@/graphql/queries/schedule/my-schedule.generated"
import { useUniversityGroupsQuery } from "@/graphql/queries/universities/university-groups.generated"

const { result, error, refetch } = useUniversityGroupsQuery({ fetchPolicy: "no-cache" })
const groups = computed(() => result.value?.universityGroups ?? [])
const selected = ref<number>()
const groupId = computed({
  get: () => groups.value.find((group) => group.id === selected.value)?.id ?? groups.value[0]?.id,
  set: (value) => {
    selected.value = value
  },
})
const loadWeek = computed(() => {
  const id = groupId.value
  if (id === undefined) return undefined
  return async (start: string, end: string) => {
    const { data } = await apolloClient.query<AdminGroupScheduleQuery>({
      query: AdminGroupScheduleDocument,
      fetchPolicy: "no-cache",
      variables: { groupId: id, start, end },
    })
    return data.adminGroupSchedule
  }
})
</script>
<template>
  <p v-if="error">
    Не удалось загрузить группы. <button class="underline" @click="refetch()">Повторить</button>
  </p>
  <p v-else-if="!result">Загрузка…</p>
  <div v-else-if="!groups.length" class="glass hairline rounded-card p-6 text-center">
    <p>Учебных групп пока нет</p>
    <RouterLink
      class="mt-2 inline-block text-sm font-semibold text-accent"
      to="/admin/schedule/import"
      >Импортировать расписание</RouterLink
    >
  </div>
  <section
    v-else
    class="mx-auto w-full max-w-3xl space-y-4 text-main"
    aria-label="Расписание группы"
  >
    <label class="flex flex-wrap items-center justify-between gap-2 font-medium">
      Учебная группа
      <select
        v-model="groupId"
        class="glass-field hairline h-11 w-full min-w-0 cursor-pointer rounded-input px-3 text-sm focus-glow sm:w-64"
      >
        <option v-for="group in groups" :key="group.id" :value="group.id">{{ group.title }}</option>
      </select>
    </label>
    <ScheduleCalendar v-if="loadWeek" :load-week="loadWeek" />
  </section>
</template>
