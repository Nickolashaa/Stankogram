<script setup lang="ts">
import { ref } from "vue"
import AdminScheduleTable from "@/components/admin-schedule-table.vue"
import { useScheduleSubjectsQuery } from "@/graphql/queries/schedule/admin.generated"

const searchQuery = ref("")
const { result, loading, error, refetch } = useScheduleSubjectsQuery(
  () => ({ searchQuery: searchQuery.value.trim() || undefined }),
  { fetchPolicy: "no-cache", debounce: 200 },
)
</script>

<template>
  <AdminScheduleTable
    v-model="searchQuery"
    :columns="['№', 'Название предмета']"
    placeholder="Название предмета..."
    :total="result?.scheduleSubjects.length ?? 0"
    :loading="loading"
    :failed="!!error"
    empty-text="Предметы не найдены"
    @retry="refetch()"
  >
    <tr
      v-for="(name, index) in result?.scheduleSubjects"
      :key="name"
      class="hairline-b transition-colors duration-150 last:border-0 hover:bg-main/5"
    >
      <td class="w-px whitespace-nowrap px-5 py-3 text-second">{{ index + 1 }}</td>
      <td class="px-5 py-3 text-main">{{ name }}</td>
    </tr>
  </AdminScheduleTable>
</template>
