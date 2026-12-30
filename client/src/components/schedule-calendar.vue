<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { useIntervalFn } from "@vueuse/core"
import type { ScheduleWeekFragment } from "@/graphql/queries/schedule/my-schedule.generated"
import { lessonTypes, moscowNow, shiftDay, startOfWeek } from "@/lib/schedule"
import ScheduleDatePicker from "@/components/schedule-date-picker.vue"

const props = defineProps<{
  teaching?: boolean
  loadWeek: (start: string, end: string) => Promise<ScheduleWeekFragment>
}>()

const now = ref(moscowNow())
const selected = defineModel<string>("day", { default: () => moscowNow().day })
const schedule = ref<ScheduleWeekFragment>()
const error = ref(false)
const weekly = ref(false)
const monday = computed(() => startOfWeek(selected.value))
const week = computed(() => Array.from({ length: 7 }, (_, i) => shiftDay(monday.value, i)))
const heading = new Intl.DateTimeFormat("ru-RU", {
  timeZone: "UTC",
  day: "numeric",
  month: "long",
  weekday: "long",
})

useIntervalFn(() => {
  now.value = moscowNow()
}, 30000)

let request = 0
async function load() {
  const id = ++request
  schedule.value = undefined
  error.value = false
  try {
    const data = await props.loadWeek(monday.value, shiftDay(monday.value, 6))
    if (id === request) schedule.value = data
  } catch {
    if (id === request) error.value = true
  }
}
watch([monday, () => props.loadWeek], load, { immediate: true })

function blocksFor(day: string) {
  const lessons = schedule.value?.lessons.filter((item) => item.day === day) ?? []
  const next = lessons.find((item) => item.start > now.value.time)
  const blocks: { start: string; end: string; status: string; items: typeof lessons }[] = []
  for (const item of lessons) {
    const { start, end } = item
    const last = blocks.at(-1)
    if (last && last.start === start && last.end === end) {
      last.items.push(item)
      continue
    }
    let status = ""
    if (day === now.value.day) {
      if (start <= now.value.time && end > now.value.time) status = "Сейчас"
      else if (start === next?.start) status = "Далее"
    }
    blocks.push({ start, end, status, items: [item] })
  }
  return blocks
}

const agenda = computed(() => {
  const days = weekly.value ? week.value : [selected.value]
  return days.map((day) => ({ day, blocks: blocksFor(day) })).filter(({ blocks }) => blocks.length)
})
</script>

<template>
  <div class="@container">
    <div
      class="grid grid-cols-1 gap-4 @min-[38rem]:grid-cols-[minmax(0,1fr)_298px] @min-[38rem]:gap-6"
    >
      <aside
        class="space-y-4 self-start [@media(min-height:440px)]:@min-[38rem]:sticky @min-[38rem]:top-4 @min-[38rem]:col-start-2 @min-[38rem]:row-start-1"
      >
        <div
          class="hairline grid grid-cols-2 overflow-hidden rounded-lg bg-white text-sm [.dark_&]:bg-card"
          role="group"
          aria-label="Период расписания"
        >
          <button
            v-for="mode in [false, true]"
            :key="String(mode)"
            class="focus-ring h-9 cursor-pointer focus-visible:-outline-offset-2 last:hairline-l"
            :class="weekly === mode ? 'bg-accent/15' : 'hover:bg-main/5'"
            :aria-pressed="weekly === mode"
            @click="weekly = mode"
          >
            {{ mode ? "Неделя" : "День" }}
          </button>
        </div>
        <ScheduleDatePicker
          v-model="selected"
          :today="now.day"
          :highlighted-week="weekly ? week : []"
        />
      </aside>

      <div
        class="@container/agenda hairline flex min-h-44 min-w-0 flex-col rounded-xl bg-white [.dark_&]:bg-card @min-[38rem]:col-start-1 @min-[38rem]:row-start-1"
      >
        <div v-if="error" class="m-auto p-5 text-center" role="alert">
          Не удалось загрузить расписание.
          <button class="cursor-pointer text-accent underline" @click="load">Повторить</button>
        </div>
        <div v-else-if="!agenda.length" class="m-auto p-5 text-center" role="status">
          <p v-if="!schedule" class="text-second">Загрузка…</p>
          <p v-else-if="!schedule.available" class="font-semibold">Расписание ещё не загружено</p>
          <template v-else>
            <p class="font-semibold">Нет занятий</p>
            <p class="mt-1.5 text-sm text-second">
              {{ weekly ? "На выбранной неделе нет занятий" : "В этот день занятий нет" }}
            </p>
          </template>
        </div>
        <section v-for="{ day, blocks } in agenda" :key="day">
          <h2
            class="hairline-b px-4 py-4 font-semibold first-letter:uppercase @sm/agenda:px-6 @sm/agenda:text-lg"
          >
            <time :datetime="day">{{ heading.format(new Date(day)) }}</time>
          </h2>
          <div class="space-y-4 p-3 @sm/agenda:p-5">
            <div
              v-for="block in blocks"
              :key="block.start + block.end"
              class="flex gap-2 @sm/agenda:gap-5"
            >
              <div
                class="flex w-14 shrink-0 flex-col items-center gap-2 py-2 tabular-nums @sm/agenda:w-16"
              >
                <strong class="font-semibold @sm/agenda:text-lg">{{ block.start }}</strong>
                <span
                  v-if="block.status"
                  class="rounded-full bg-accent/10 px-2 py-1 text-xs font-semibold text-accent"
                  >{{ block.status }}</span
                >
                <div class="w-px flex-1 bg-main/15" />
                <span class="text-sm text-second">{{ block.end }}</span>
              </div>
              <div
                class="hairline min-w-0 flex-1 divide-y divide-main/10 rounded-xl"
                :class="{
                  'ring-2 ring-accent': block.status === 'Сейчас',
                  'ring-1 ring-accent/50': block.status === 'Далее',
                }"
              >
                <article
                  v-for="lesson in block.items"
                  :key="lesson.id + lesson.subgroup"
                  class="wrap-anywhere p-3 @sm/agenda:p-4"
                >
                  <div
                    class="mb-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs font-medium text-second"
                  >
                    <span class="flex items-center gap-1.5"
                      ><i
                        class="h-2 w-2 rounded-full"
                        :class="
                          {
                            LECTURE: 'bg-sky-500',
                            SEMINAR: 'bg-amber-500',
                            LABORATORY: 'bg-violet-500',
                          }[lesson.kind]
                        "
                      />{{ lessonTypes[lesson.kind] }}</span
                    >
                    <span>{{ lesson.format === "REMOTE" ? "Дистанционно" : "Очно" }}</span>
                  </div>
                  <h3
                    class="flex items-start justify-between gap-2 font-semibold leading-snug wrap-anywhere @sm/agenda:text-lg"
                  >
                    <span class="min-w-0">{{ lesson.subject }}</span>
                    <span
                      v-if="lesson.subgroup"
                      class="shrink-0 rounded-lg bg-accent/12 px-2 py-1 text-xs text-accent"
                    >
                      {{ lesson.subgroup }}
                    </span>
                  </h3>
                  <p v-if="lesson.room" class="mt-1 text-sm font-semibold">
                    Ауд. {{ lesson.room }}
                  </p>
                  <p class="mt-2 text-sm text-second">
                    {{ teaching ? lesson.groups.join(" · ") : lesson.teacher }}
                  </p>
                </article>
              </div>
            </div>
          </div>
        </section>
        <p v-if="agenda.length" class="mt-auto pb-4 text-center text-xs text-second">
          Время московское
        </p>
      </div>
    </div>
  </div>
</template>
