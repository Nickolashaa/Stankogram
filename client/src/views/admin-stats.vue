<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useStatsStore } from "@/stores/stats"
import { formatBytes, formatNumber, plural } from "@/lib/format"
import { notify } from "@/lib/notify"
import AdminPage from "@/components/admin-page.vue"
import AdminStatTile from "@/components/admin-stat-tile.vue"
import AdminMessagesChart from "@/components/admin-messages-chart.vue"
import AdminTopChats from "@/components/admin-top-chats.vue"
import Button from "@/components/button.vue"

const RANGES = [7, 14, 30] as const

const statsStore = useStatsStore()
const { stats } = storeToRefs(statsStore)

const days = ref<(typeof RANGES)[number]>(14)
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    await statsStore.fetchStats(days.value)
  } catch {
    notify.error("Не удалось загрузить статистику")
  } finally {
    loading.value = false
  }
}

watch(days, load, { immediate: true })

const periodTotal = computed(
  () => stats.value?.messagesByDay.reduce((sum, day) => sum + day.count, 0) ?? 0,
)

function count(value: number, forms: [string, string, string]) {
  return `${formatNumber(value)} ${plural(value, forms)}`
}
</script>

<template>
  <AdminPage title="Статистика">
    <template #actions>
      <Button
        variant="soft"
        icon="refresh"
        :short-mode="false"
        class="w-full @xl/admin:w-auto"
        :disabled="loading"
        @click="load"
      >
        Обновить
      </Button>
    </template>

    <p v-if="stats === null" class="m-0 py-10 text-center text-sm text-second">
      {{ loading ? "Загрузка..." : "Нет данных" }}
    </p>

    <template v-else>
      <div
        class="grid grid-cols-1 gap-3 @sm/admin:grid-cols-2 @2xl/admin:gap-4 @5xl/admin:grid-cols-4"
      >
        <AdminStatTile
          icon="users"
          label="Пользователи"
          :value="formatNumber(stats.users.total)"
          :hint="`${count(stats.users.students, ['студент', 'студента', 'студентов'])} · ${count(stats.users.teachers, ['преподаватель', 'преподавателя', 'преподавателей'])}`"
        />
        <AdminStatTile
          icon="home"
          label="Онлайн сейчас"
          :value="formatNumber(stats.users.online)"
          :hint="`из ${count(stats.users.total - stats.users.blocked, ['пользователя', 'пользователей', 'пользователей'])} с доступом`"
        />
        <AdminStatTile
          icon="send"
          label="Сообщений сегодня"
          :value="formatNumber(stats.messages.today)"
          :hint="`за 7 дней: ${formatNumber(stats.messages.week)}`"
        />
        <AdminStatTile
          icon="chats"
          label="Писали за 7 дней"
          :value="formatNumber(stats.messages.activeUsersWeek)"
          :hint="`${Math.round((stats.messages.activeUsersWeek / Math.max(1, stats.users.total)) * 100)}% всех пользователей`"
        />
      </div>

      <div class="grid grid-cols-1 gap-4 @5xl/admin:grid-cols-3">
        <section
          class="glass hairline shadow-card flex min-w-0 flex-col gap-5 rounded-card p-5 @5xl/admin:col-span-2"
        >
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div class="flex flex-col gap-0.5">
              <h2 class="m-0 text-lg font-semibold tracking-tight text-main">Сообщения по дням</h2>
              <span class="text-sm text-second">
                {{ count(periodTotal, ["сообщение", "сообщения", "сообщений"]) }} за
                {{ count(days, ["день", "дня", "дней"]) }}
              </span>
            </div>
            <div class="flex gap-1 rounded-input bg-main/6 p-1" role="group" aria-label="Период">
              <button
                v-for="range in RANGES"
                :key="range"
                type="button"
                class="press cursor-pointer rounded-input px-3 py-1.5 text-sm font-medium"
                :class="
                  days === range ? 'bg-bg text-main shadow-card' : 'text-second hover:text-main'
                "
                :aria-pressed="days === range"
                @click="days = range"
              >
                {{ range }} дн.
              </button>
            </div>
          </div>
          <AdminMessagesChart :days="stats.messagesByDay" />
        </section>

        <section class="glass hairline shadow-card flex min-w-0 flex-col gap-5 rounded-card p-5">
          <div class="flex flex-col gap-0.5">
            <h2 class="m-0 text-lg font-semibold tracking-tight text-main">Самые активные чаты</h2>
            <span class="text-sm text-second">По числу сообщений за 7 дней</span>
          </div>
          <AdminTopChats :chats="stats.topChats" />
        </section>
      </div>

      <div
        class="grid grid-cols-1 gap-3 @sm/admin:grid-cols-2 @2xl/admin:gap-4 @5xl/admin:grid-cols-4"
      >
        <AdminStatTile
          icon="graduation"
          label="Учебные чаты"
          :value="formatNumber(stats.chats.university)"
          :hint="`без группы: ${count(stats.users.withoutGroup, ['пользователь', 'пользователя', 'пользователей'])}`"
        />
        <AdminStatTile
          icon="chats"
          label="Групповые чаты"
          :value="formatNumber(stats.chats.public)"
          :hint="`личных переписок: ${formatNumber(stats.chats.private)}`"
        />
        <AdminStatTile
          icon="clip"
          label="Файлы"
          :value="formatNumber(stats.attachments.count)"
          :hint="`занимают ${formatBytes(stats.attachments.totalSize)}`"
        />
        <AdminStatTile
          icon="lock"
          label="Заблокировано"
          :value="formatNumber(stats.users.blocked)"
          hint="Не могут войти в систему"
        />
      </div>

      <p class="m-0 text-xs text-second">
        Всего сообщений за всё время: {{ formatNumber(stats.messages.total) }}. Дни считаются по
        часовому поясу браузера.
      </p>
    </template>
  </AdminPage>
</template>
