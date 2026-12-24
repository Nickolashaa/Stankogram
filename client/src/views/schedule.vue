<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { useIntervalFn } from "@vueuse/core"
import { useRouter } from "vue-router"
import { apolloClient } from "@/api"
import { EUserRole } from "@/graphql/base-types"
import {
  MyScheduleDocument,
  type MyScheduleQuery,
} from "@/graphql/queries/schedule/my-schedule.generated"
import { useAuthStore } from "@/stores/auth"
import { canViewSchedule, lessonTypes, moscowNow } from "@/lib/schedule"
import NavIcon from "@/components/nav-icon.vue"

const auth = useAuthStore()
const router = useRouter()
const teaching = computed(() => auth.user?.role === EUserRole.Teacher)
const now = ref(moscowNow())
const selected = ref(now.value.day)
const schedule = ref<MyScheduleQuery["mySchedule"]>()
const error = ref(false)
const dayNames = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
useIntervalFn(() => {
  now.value = moscowNow()
}, 30000)

function shift(day: string, count: number) {
  const date = new Date(day)
  date.setUTCDate(date.getUTCDate() + count)
  return date.toISOString().slice(0, 10)
}
const monday = computed(() =>
  shift(selected.value, -(new Date(selected.value).getUTCDay() + 6) % 7),
)
const week = computed(() => dayNames.map((name, i) => ({ name, day: shift(monday.value, i) })))
const range = computed(() =>
  new Intl.DateTimeFormat("ru-RU", {
    timeZone: "UTC",
    day: "numeric",
    month: "long",
    year: "numeric",
  }).formatRange(new Date(monday.value), new Date(shift(monday.value, 6))),
)
const heading = computed(() =>
  new Date(selected.value).toLocaleDateString("ru-RU", {
    timeZone: "UTC",
    day: "numeric",
    month: "long",
    weekday: "long",
  }),
)

let request = 0
async function load() {
  const id = ++request
  schedule.value = undefined
  error.value = false
  if (!canViewSchedule(auth.user)) {
    await router.replace("/home")
    return
  }
  try {
    const { data } = await apolloClient.query<MyScheduleQuery>({
      query: MyScheduleDocument,
      fetchPolicy: "no-cache",
      variables: { start: monday.value, end: shift(monday.value, 6) },
    })
    if (id === request) schedule.value = data.mySchedule
  } catch {
    if (id === request) error.value = true
  }
}
watch([monday, () => auth.user?.id, () => auth.user?.universityGroup?.id, teaching], load, {
  immediate: true,
})

const blocks = computed(() => {
  const lessons = schedule.value?.lessons.filter((item) => item.day === selected.value) ?? []
  const groups: { start: string; end: string; items: typeof lessons }[] = []
  for (const item of lessons) {
    const last = groups.at(-1)
    if (last && last.start === item.start && last.end === item.end) last.items.push(item)
    else groups.push({ start: item.start, end: item.end, items: [item] })
  }
  return groups
})
const next = computed(() => blocks.value.find((item) => item.start > now.value.time)?.start)
function status(start: string, end: string) {
  if (selected.value !== now.value.day) return ""
  if (start <= now.value.time && end > now.value.time) return "Сейчас"
  return start === next.value ? "Далее" : ""
}
function selectDate(event: Event) {
  const input = event.target as HTMLInputElement
  if (input.value && input.validity.valid) selected.value = input.value
  else input.value = selected.value
}
</script>

<template>
  <section
    aria-label="Расписание"
    class="mx-auto max-w-3xl animate-appear px-4 py-6 text-main sm:px-8 lg:py-10"
  >
    <header class="mb-6 flex flex-wrap items-center justify-between gap-3">
      <h1 class="text-2xl font-semibold tracking-tight sm:text-3xl">Расписание</h1>
      <span
        class="max-w-full break-words rounded-full bg-accent/12 px-3 py-1 text-sm font-semibold text-accent"
        >{{ teaching ? "Преподаватель" : auth.user?.universityGroup?.title }}</span
      >
    </header>
    <div class="glass hairline rounded-card p-2 shadow-card sm:p-4">
      <div class="mb-3 flex items-center justify-between">
        <button
          class="press focus-ring rounded-input p-3 hover:bg-main/5"
          aria-label="Предыдущая неделя"
          @click="selected = shift(selected, -7)"
        >
          <NavIcon name="arrow-right" class="rotate-180" />
        </button>
        <label
          class="relative flex items-center gap-2 text-center text-sm font-semibold sm:text-base focus-within:ring-2 focus-within:ring-accent"
        >
          <NavIcon name="calendar" :size="17" class="text-accent" />
          {{ range }}
          <input
            type="date"
            class="absolute inset-0 w-full cursor-pointer opacity-0"
            aria-label="Выбрать дату"
            :value="selected"
            min="1901-01-01"
            max="9998-12-31"
            @click="($event.target as HTMLInputElement).showPicker?.()"
            @change="selectDate"
          />
        </label>
        <button
          class="press focus-ring rounded-input p-3 hover:bg-main/5"
          aria-label="Следующая неделя"
          @click="selected = shift(selected, 7)"
        >
          <NavIcon name="arrow-right" />
        </button>
      </div>
      <div class="grid grid-cols-7 gap-1 sm:gap-2">
        <button
          v-for="{ name, day } in week"
          :key="day"
          class="press focus-ring flex flex-col items-center gap-1 rounded-input py-2"
          :class="
            day === selected
              ? 'accent-surface glow-accent text-bg'
              : day === now.day
                ? 'bg-accent/10 text-accent'
                : 'hover:bg-main/5'
          "
          :aria-pressed="day === selected"
          @click="selected = day"
        >
          <span class="text-xs">{{ name }}</span
          ><strong class="text-lg font-semibold">{{ Number(day.slice(-2)) }}</strong>
          <span
            class="h-1 w-1 rounded-full"
            :class="{ 'bg-current': schedule?.lessons.some((item) => item.day === day) }"
          />
        </button>
      </div>
    </div>
    <div class="mb-4 mt-7 flex items-center justify-between gap-2">
      <h2 class="font-semibold first-letter:uppercase sm:text-lg">{{ heading }}</h2>
      <button
        class="press rounded-full bg-accent/10 px-3 py-2 text-sm font-semibold text-accent"
        @click="selected = now.day"
      >
        Сегодня
      </button>
    </div>
    <div v-if="error" class="py-8 text-center">
      Не удалось загрузить расписание.
      <button class="text-accent underline" @click="load">Повторить</button>
    </div>
    <p
      v-else-if="!schedule || !blocks.length"
      class="glass hairline rounded-card px-4 py-12 text-center text-second"
      role="status"
    >
      {{
        !schedule
          ? "Загрузка…"
          : schedule.available
            ? "В этот день занятий нет"
            : "Расписание ещё не загружено"
      }}
    </p>
    <div v-for="block in blocks" :key="block.start + block.end" class="mb-4 flex gap-3 sm:gap-5">
      <div class="flex w-14 shrink-0 flex-col items-center gap-2 py-2 tabular-nums sm:w-16">
        <strong class="font-semibold sm:text-lg">{{ block.start }}</strong>
        <span
          v-if="status(block.start, block.end)"
          class="rounded-full bg-accent/10 px-2 py-1 text-xs font-semibold text-accent"
          >{{ status(block.start, block.end) }}</span
        >
        <div class="w-px flex-1 bg-main/15" />
        <span class="text-sm text-second">{{ block.end }}</span>
      </div>
      <div
        class="glass hairline min-w-0 flex-1 divide-y divide-main/10 rounded-card shadow-card"
        :class="{
          'ring-2 ring-accent': status(block.start, block.end) === 'Сейчас',
          'ring-1 ring-accent/50': status(block.start, block.end) === 'Далее',
        }"
      >
        <article
          v-for="lesson in block.items"
          :key="lesson.id + lesson.subgroup"
          class="relative p-4 sm:p-5"
        >
          <div class="mb-2 flex flex-wrap items-center gap-2 text-xs font-medium text-second">
            <span class="flex items-center gap-1.5"
              ><i
                class="h-2 w-2 rounded-full"
                :class="
                  { LECTURE: 'bg-sky-500', SEMINAR: 'bg-amber-500', LABORATORY: 'bg-violet-500' }[
                    lesson.kind
                  ]
                "
              />{{ lessonTypes[lesson.kind] }}</span
            >
            · {{ lesson.format === "REMOTE" ? "Дистанционно" : "Очно" }}
          </div>
          <h3
            class="flex items-start justify-between gap-2 font-semibold leading-snug break-words sm:text-lg"
          >
            <span class="min-w-0">{{ lesson.subject }}</span>
            <span
              v-if="lesson.subgroup"
              class="rounded-lg bg-accent/12 px-2 py-1 text-xs text-accent"
            >
              {{ lesson.subgroup }}
            </span>
          </h3>
          <p v-if="lesson.room" class="mt-1 text-sm font-semibold">Ауд. {{ lesson.room }}</p>
          <p class="mt-2 text-sm text-second">
            {{ teaching ? lesson.groups.join(" · ") : lesson.teacher }}
          </p>
        </article>
      </div>
    </div>
    <p class="mt-5 text-center text-xs text-second">Время московское</p>
  </section>
</template>
<style scoped>
button {
  cursor: pointer;
}
</style>
