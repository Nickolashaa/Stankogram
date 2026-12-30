<script setup lang="ts">
import { computed, ref, useTemplateRef } from "vue"
import { useElementSize } from "@vueuse/core"
import { formatNumber, plural } from "@/lib/format"

const props = defineProps<{
  days: { date: string; count: number }[]
}>()

const X_LABEL_WIDTH = 64
const TICKS = 4

const dayFormatter = new Intl.DateTimeFormat("ru-RU", { day: "numeric", month: "short" })
const fullDayFormatter = new Intl.DateTimeFormat("ru-RU", {
  day: "numeric",
  month: "long",
  weekday: "short",
})

function parseDay(value: string) {
  const [year, month, day] = value.split("-").map(Number)
  return new Date(year ?? 1970, (month ?? 1) - 1, day ?? 1)
}

function niceStep(max: number) {
  const raw = max / TICKS
  const magnitude = 10 ** Math.floor(Math.log10(raw))
  const normalized = raw / magnitude
  const nice = normalized <= 1 ? 1 : normalized <= 2 ? 2 : normalized <= 5 ? 5 : 10
  return Math.max(1, nice * magnitude)
}

const maxCount = computed(() => Math.max(0, ...props.days.map((day) => day.count)))
const step = computed(() => niceStep(Math.max(maxCount.value, TICKS)))
const axisMax = computed(() => step.value * Math.max(1, Math.ceil(maxCount.value / step.value)))
const ticks = computed(() =>
  Array.from({ length: Math.round(axisMax.value / step.value) + 1 }, (_, i) => i * step.value),
)

const peakIndex = computed(() =>
  maxCount.value === 0 ? -1 : props.days.findIndex((day) => day.count === maxCount.value),
)
const plot = useTemplateRef<HTMLElement>("plot")
const { width: plotWidth } = useElementSize(plot)
const labelEvery = computed(() => {
  const maxLabels = Math.max(2, Math.floor(plotWidth.value / X_LABEL_WIDTH))
  return Math.max(1, Math.ceil(props.days.length / maxLabels))
})

const bars = computed(() =>
  props.days.map((day, index) => {
    const date = parseDay(day.date)
    return {
      ...day,
      index,
      height: (day.count / axisMax.value) * 100,
      short: dayFormatter.format(date).replace(".", ""),
      full: fullDayFormatter.format(date),
      showLabel: (props.days.length - 1 - index) % labelEvery.value === 0,
      description: `${fullDayFormatter.format(date)}: ${formatNumber(day.count)} ${plural(day.count, ["сообщение", "сообщения", "сообщений"])}`,
    }
  }),
)

const active = ref<number | null>(null)
const activeBar = computed(() => (active.value === null ? null : bars.value[active.value]))
</script>

<template>
  <div class="flex flex-col gap-2">
    <div class="flex gap-3">
      <div class="relative h-56 w-12 shrink-0 text-right text-xs text-second tabular-nums">
        <span
          v-for="tick in ticks"
          :key="tick"
          class="absolute right-0 translate-y-1/2 leading-none whitespace-nowrap"
          :style="{ bottom: `${(tick / axisMax) * 100}%` }"
        >
          {{ formatNumber(tick) }}
        </span>
      </div>

      <div ref="plot" class="relative h-56 min-w-0 flex-1" @mouseleave="active = null">
        <div
          v-for="tick in ticks"
          :key="tick"
          class="pointer-events-none absolute inset-x-0 border-t"
          :class="tick === 0 ? 'border-main/25' : 'border-main/8'"
          :style="{ bottom: `${(tick / axisMax) * 100}%` }"
        />

        <div class="absolute inset-0 flex items-end gap-0.5" role="list">
          <div
            v-for="bar in bars"
            :key="bar.date"
            role="listitem"
            tabindex="0"
            :aria-label="bar.description"
            class="relative flex h-full min-w-0 flex-1 cursor-default items-end justify-center outline-none focus-visible:bg-main/5"
            @mouseenter="active = bar.index"
            @focus="active = bar.index"
            @blur="active = null"
          >
            <span
              v-if="bar.index === peakIndex"
              class="pointer-events-none absolute text-xs whitespace-nowrap font-medium text-main tabular-nums"
              :style="{
                bottom: `calc(${bar.height}% + 4px)`,
                right: bar.index === bars.length - 1 ? 0 : undefined,
              }"
            >
              {{ formatNumber(bar.count) }}
            </span>
            <div
              class="w-full max-w-6 rounded-t-[4px] transition-colors duration-150"
              :class="active === bar.index ? 'bg-accent-hover' : 'bg-accent'"
              :style="{ height: bar.count === 0 ? '0' : `max(${bar.height}%, 2px)` }"
            />
          </div>
        </div>

        <div
          v-if="activeBar"
          class="glass-strong hairline shadow-float pointer-events-none absolute z-10 flex w-max max-w-40 -translate-x-1/2 flex-col gap-0.5 rounded-input px-3 py-2 text-xs wrap-anywhere"
          :style="{
            left: `clamp(4rem, ${((activeBar.index + 0.5) / bars.length) * 100}%, 100% - 5rem)`,
            bottom: `calc(${Math.min(activeBar.height, 80)}% + 24px)`,
          }"
        >
          <span class="text-second">{{ activeBar.full }}</span>
          <span class="font-semibold text-main tabular-nums">
            {{ formatNumber(activeBar.count) }}
            {{ plural(activeBar.count, ["сообщение", "сообщения", "сообщений"]) }}
          </span>
        </div>
      </div>
    </div>

    <div class="flex gap-3">
      <div class="w-12 shrink-0" />
      <div class="relative h-4 min-w-0 flex-1 text-xs text-second">
        <template v-for="bar in bars" :key="bar.date">
          <span
            v-if="bar.showLabel"
            class="absolute top-0 -translate-x-1/2 whitespace-nowrap"
            :style="{
              left: `clamp(1.5rem, ${((bar.index + 0.5) / bars.length) * 100}%, 100% - 1.5rem)`,
            }"
          >
            {{ bar.short }}
          </span>
        </template>
      </div>
    </div>

    <table class="sr-only">
      <caption>
        Сообщения по дням
      </caption>
      <thead>
        <tr>
          <th scope="col">День</th>
          <th scope="col">Сообщений</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="bar in bars" :key="bar.date">
          <td>{{ bar.full }}</td>
          <td>{{ bar.count }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
