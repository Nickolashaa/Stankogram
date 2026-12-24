<script setup lang="ts">
import { computed } from "vue"
import type { ScheduleImportHistoryQuery } from "@/graphql/queries/schedule/admin.generated"

type Report = ScheduleImportHistoryQuery["scheduleImportHistory"][number]["report"]
const props = defineProps<{ report: Report; published: boolean }>()
const signatures = computed(() =>
  props.report.teachers.filter((t) => t.id === null).map((t) => t.name),
)
const total = (key: "added" | "changed" | "removed" | "total") =>
  props.report.files.reduce((sum, f) => sum + f[key], 0)
const conflicts = computed(() => new Set(props.report.files.flatMap((f) => f.conflicts)))
</script>

<template>
  <div class="space-y-3 break-words">
    <div class="grid grid-cols-2 gap-2 sm:grid-cols-4">
      <div
        v-for="[label, count] in [
          ['Занятий', total('total')],
          ['Добавлено', total('added')],
          ['Изменено', total('changed')],
          ['Удалено', total('removed')],
        ]"
        :key="label"
        class="rounded-input bg-main/5 p-3"
      >
        <p class="text-xs text-second">{{ label }}</p>
        <strong class="text-xl tabular-nums">{{ count }}</strong>
      </div>
    </div>
    <p class="text-sm">
      Привязано преподавателей — {{ report.teachers.filter((t) => t.userId !== null).length }} из
      {{ report.teachers.length }} · Пересечений — {{ conflicts.size }}
    </p>
    <p v-if="published">
      Создано отдельных занятий — {{ report.createdLessons }}, удалено —
      {{ report.deletedLessons }}. Обновлено привязок —
      {{ report.teachers.filter((t) => t.previousUserId !== t.userId).length }}.
    </p>
    <div
      v-if="report.newGroups.length || report.newSubjects.length || signatures.length"
      class="space-y-1 rounded-input bg-accent/8 p-4 text-sm"
    >
      <h3 class="font-semibold">{{ published ? "Создано при публикации" : "Новые объекты" }}</h3>
      <p v-if="report.newGroups.length">
        Группы и одноимённые чаты (по {{ report.newGroups.length }}) —
        {{ report.newGroups.join(", ") }}
      </p>
      <p v-if="report.newSubjects.length">
        Предметы ({{ report.newSubjects.length }}) — {{ report.newSubjects.join(", ") }}
      </p>
      <p v-if="signatures.length">
        Подписи преподавателей ({{ signatures.length }}) — {{ signatures.join(", ") }}
      </p>
    </div>
    <details
      v-for="(file, index) in report.files"
      :key="index"
      class="hairline rounded-input p-3 text-sm"
      :open="!!file.errors.length"
    >
      <summary class="cursor-pointer">
        <b>{{ file.group || file.filename }}</b> · {{ file.total }} занятий · +{{ file.added }} /
        ~{{ file.changed }} / −{{ file.removed }}
        <span v-if="file.errors.length" class="font-semibold text-red-500">
          · Ошибок — {{ file.errors.length }}</span
        >
        <span v-if="file.warnings.length || file.conflicts.length" class="font-semibold">
          · Предупреждений — {{ file.warnings.length }} · Пересечений —
          {{ file.conflicts.length }}</span
        >
      </summary>
      <div class="mt-3 space-y-2">
        <p class="text-second">{{ file.filename }}</p>
        <slot name="details" :index="index" />
        <p v-for="(issue, i) in file.errors" :key="i" class="font-medium text-red-500">
          {{ issue }}
        </p>
        <p v-for="(issue, i) in file.warnings" :key="i">{{ issue }}</p>
        <details
          v-for="[title, items] in [
            ['Пересечения', file.conflicts],
            ['Изменения', file.differences],
          ] as const"
          v-show="items.length"
          :key="title"
        >
          <summary class="cursor-pointer font-semibold">{{ title }} ({{ items.length }})</summary>
          <ul class="mt-2 max-h-80 space-y-1 overflow-y-auto">
            <li v-for="(item, i) in items" :key="i">{{ item }}</li>
          </ul>
        </details>
      </div>
    </details>
  </div>
</template>
