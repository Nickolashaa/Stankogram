<script setup lang="ts">
import { computed, nextTick, ref, useTemplateRef } from "vue"
import { shiftDay, startOfWeek } from "@/lib/schedule"
import NavIcon from "@/components/nav-icon.vue"

const selected = defineModel<string>({ required: true })
defineProps<{ today: string; highlightedWeek: string[] }>()

const expanded = ref(true)
const minDate = "1901-01-01"
const maxDate = "9998-12-31"
const weekdays = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
const dateFormat = new Intl.DateTimeFormat("ru-RU", { timeZone: "UTC" })
const monthFormat = new Intl.DateTimeFormat("ru-RU", {
  timeZone: "UTC",
  month: "long",
  year: "numeric",
})
const month = ref(selected.value.slice(0, 7))
const first = computed(() => month.value + "-01")
const title = computed(() =>
  monthFormat
    .formatToParts(new Date(first.value))
    .filter((part) => part.type === "month" || part.type === "year")
    .map((part) => part.value)
    .join(" "),
)
const days = computed(() => {
  const start = startOfWeek(first.value)
  return Array.from({ length: 42 }, (_, i) => shiftDay(start, i))
})
const grid = useTemplateRef("grid")
const tabStop = computed(() =>
  selected.value.startsWith(month.value) ? selected.value : first.value,
)

function changeMonth(offset: number) {
  const date = new Date(first.value)
  date.setUTCMonth(date.getUTCMonth() + offset)
  month.value = date.toISOString().slice(0, 7)
}

function choose(day: string) {
  if (day < minDate || day > maxDate) return
  selected.value = day
  month.value = day.slice(0, 7)
}

function selectDate(event: Event) {
  const input = event.target as HTMLInputElement
  if (input.value && input.validity.valid) choose(input.value)
  else input.value = selected.value
}

async function move(day: string, offset: number) {
  choose(shiftDay(day, offset))
  await nextTick()
  grid.value?.querySelector<HTMLButtonElement>('[tabindex="0"]')?.focus()
}
</script>

<template>
  <div class="hairline rounded-xl bg-white [.dark_&]:bg-card text-sm">
    <div class="relative flex h-[52px] items-center gap-2 px-4">
      <span class="font-semibold">Выберите дату</span>
      <time class="ml-auto text-second" :datetime="selected">{{
        dateFormat.format(new Date(selected))
      }}</time>
      <button
        class="focus-ring rounded-xl after:absolute after:inset-0 @min-[38rem]:hidden"
        :aria-label="expanded ? 'Свернуть календарь' : 'Развернуть календарь'"
        :aria-expanded="expanded"
        @click="expanded = !expanded"
      >
        <NavIcon :name="expanded ? 'chevron-up' : 'chevron-down'" :size="16" />
      </button>
    </div>
    <div class="hairline-t @min-[38rem]:block" :class="{ hidden: !expanded }">
      <div class="flex h-12 items-center justify-between pl-4 pr-2">
        <label
          class="relative rounded-sm font-medium text-accent focus-within:ring-2 focus-within:ring-accent"
        >
          <span aria-live="polite">{{ title }}</span>
          <input
            type="date"
            class="absolute inset-0 w-full cursor-pointer opacity-0"
            aria-label="Выбрать дату"
            :value="selected"
            :min="minDate"
            :max="maxDate"
            @click="($event.target as HTMLInputElement).showPicker?.()"
            @change="selectDate"
          />
        </label>
        <button
          class="press focus-ring grid size-8 place-items-center rounded-full hover:bg-main/5"
          aria-label="Предыдущий месяц"
          :disabled="minDate.startsWith(month)"
          @click="changeMonth(-1)"
        >
          <NavIcon name="chevron-up" class="-rotate-90" :size="16" />
        </button>
        <button
          class="press focus-ring rounded-lg px-1 py-2 hover:bg-main/5"
          @click="choose(today)"
        >
          Сегодня
        </button>
        <button
          class="press focus-ring grid size-8 place-items-center rounded-full hover:bg-main/5"
          aria-label="Следующий месяц"
          :disabled="maxDate.startsWith(month)"
          @click="changeMonth(1)"
        >
          <NavIcon name="chevron-up" class="rotate-90" :size="16" />
        </button>
      </div>
      <div ref="grid" class="mx-auto grid max-w-80 grid-cols-7 px-3 sm:px-5">
        <span
          v-for="name in weekdays"
          :key="name"
          class="grid h-9 place-items-center text-xs font-medium uppercase text-second"
          >{{ name }}</span
        >
        <button
          v-for="day in days"
          :key="day"
          class="focus-ring grid h-9 place-items-center"
          :class="{
            'bg-accent/10': highlightedWeek.includes(day),
            'rounded-l-full': day === highlightedWeek[0],
            'rounded-r-full': day === highlightedWeek[6],
            'text-second': !day.startsWith(month),
          }"
          :aria-label="dateFormat.format(new Date(day))"
          :aria-pressed="day === selected"
          :aria-current="day === today ? 'date' : undefined"
          :tabindex="day === tabStop ? 0 : -1"
          :disabled="day < minDate || day > maxDate"
          @click="choose(day)"
          @keydown.left.prevent="move(day, -1)"
          @keydown.right.prevent="move(day, 1)"
          @keydown.up.prevent="move(day, -7)"
          @keydown.down.prevent="move(day, 7)"
        >
          <span
            class="grid size-9 max-w-full place-items-center rounded-full"
            :class="
              day === selected
                ? 'bg-accent font-semibold text-bg'
                : day === today
                  ? 'font-semibold text-accent ring-1 ring-inset ring-accent'
                  : 'hover:bg-main/5'
            "
            >{{ Number(day.slice(-2)) }}</span
          >
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
button:enabled {
  cursor: pointer;
}
</style>
