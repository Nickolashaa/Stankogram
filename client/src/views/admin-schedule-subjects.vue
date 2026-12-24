<script setup lang="ts">
import { useScheduleSubjectsQuery } from "@/graphql/queries/schedule/admin.generated"
const { result, error, refetch } = useScheduleSubjectsQuery({ fetchPolicy: "no-cache" })
</script>
<template>
  <p v-if="error">
    Не удалось загрузить предметы. <button class="underline" @click="refetch()">Повторить</button>
  </p>
  <p v-else-if="!result">Загрузка…</p>
  <section v-else class="glass hairline space-y-3 rounded-card p-4 shadow-card sm:p-6">
    <h2 class="text-lg font-semibold">Предметы · {{ result.scheduleSubjects.length }}</h2>
    <p v-if="!result.scheduleSubjects.length" class="text-sm text-second">
      Предметы появятся после импорта расписания.
    </p>
    <ul v-else class="divide-y divide-main/10 text-sm">
      <li v-for="name in result.scheduleSubjects" :key="name" class="break-words py-3">
        {{ name }}
      </li>
    </ul>
  </section>
</template>
