<script setup lang="ts">
import { computed, watchEffect } from "vue"
import { useRouter } from "vue-router"
import { apolloClient } from "@/api"
import ScheduleCalendar from "@/components/schedule-calendar.vue"
import { EUserRole } from "@/graphql/base-types"
import {
  MyScheduleDocument,
  type MyScheduleQuery,
} from "@/graphql/queries/schedule/my-schedule.generated"
import { useAuthStore } from "@/stores/auth"
import { canViewSchedule } from "@/lib/schedule"

const auth = useAuthStore()
const router = useRouter()
const teaching = computed(() => auth.user?.role === EUserRole.Teacher)
watchEffect(() => {
  if (!canViewSchedule(auth.user)) void router.replace("/home")
})

async function loadWeek(start: string, end: string) {
  const { data } = await apolloClient.query<MyScheduleQuery>({
    query: MyScheduleDocument,
    fetchPolicy: "no-cache",
    variables: { start, end },
  })
  return data.mySchedule
}
</script>

<template>
  <section
    aria-label="Расписание"
    class="mx-auto w-full max-w-[84rem] animate-appear px-4 py-6 text-main sm:px-8 lg:py-10"
  >
    <header class="mb-6 flex flex-wrap items-center justify-between gap-3">
      <h1 class="text-2xl font-semibold tracking-tight sm:text-3xl">Расписание</h1>
      <span
        class="max-w-full break-words rounded-full bg-accent/12 px-3 py-1 text-sm font-semibold text-accent"
        >{{ teaching ? "Преподаватель" : auth.user?.universityGroup?.title }}</span
      >
    </header>
    <ScheduleCalendar
      v-if="canViewSchedule(auth.user)"
      :key="`${auth.user?.id}-${auth.user?.role}-${auth.user?.universityGroup?.id}`"
      :teaching="teaching"
      :load-week="loadWeek"
    />
  </section>
</template>
