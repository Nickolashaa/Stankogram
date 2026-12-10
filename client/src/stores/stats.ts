import { defineStore } from "pinia"
import { ref } from "vue"
import { apolloClient } from "@/api"
import {
  AdminStatsDocument,
  type AdminStatsQuery,
} from "@/graphql/queries/stats/admin-stats.generated"

export type AdminStats = AdminStatsQuery["adminStats"]

export const useStatsStore = defineStore("stats", () => {
  const stats = ref<AdminStats | null>(null)

  async function fetchStats(days: number) {
    const { data } = await apolloClient.query({
      query: AdminStatsDocument,
      variables: { days, timezone: Intl.DateTimeFormat().resolvedOptions().timeZone },
      fetchPolicy: "network-only",
    })

    stats.value = data.adminStats
  }

  return { stats, fetchStats }
})
