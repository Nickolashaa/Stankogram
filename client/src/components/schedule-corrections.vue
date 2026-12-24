<script setup lang="ts">
import { computed } from "vue"
import { lessonTypes } from "@/lib/schedule"
import type { ScheduleReportFragment } from "@/graphql/mutations/schedule/import.generated"
import type { ScheduleDirectoryQuery } from "@/graphql/queries/schedule/admin.generated"

const files = defineModel<ScheduleReportFragment["files"]>({ required: true })
const props = defineProps<{ directory: ScheduleDirectoryQuery }>()
const subjects = computed(
  () =>
    new Set([
      ...props.directory.scheduleSubjects,
      ...files.value.flatMap((f) => f.records.map((r) => r.subject)),
    ]),
)
const teachers = computed(
  () =>
    new Set([
      ...props.directory.scheduleTeachers.map((t) => t.name),
      ...files.value.flatMap((f) => f.records.map((r) => r.teacher)),
    ]),
)
const days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб"]
</script>

<template>
  <datalist id="group-options">
    <option v-for="group in directory.universityGroups" :key="group.id" :value="group.title" />
  </datalist>
  <datalist id="subject-options">
    <option v-for="name in subjects" :key="name" :value="name" />
  </datalist>
  <datalist id="teacher-options">
    <option v-for="name in teachers" :key="name" :value="name" />
  </datalist>
  <details
    v-for="file in files"
    :key="file.fileId"
    class="hairline rounded-input p-4 text-sm"
    :open="!!file.errors.length"
  >
    <summary class="cursor-pointer break-words font-semibold">
      {{ file.filename }} · {{ file.records.length }} записей
    </summary>
    <p v-if="!file.records.length" class="mt-2">Отмените импорт и замените файл.</p>
    <template v-else>
      <label class="my-4 block"
        >Учебная группа<input
          v-model.trim="file.group"
          list="group-options"
          maxlength="100"
          required
      /></label>
      <details
        v-for="(row, i) in file.records"
        :key="i"
        class="hairline-t py-3"
        :open="!!row.error"
      >
        <summary class="cursor-pointer break-words">
          {{ days[row.day] }} · {{ row.first
          }}<span v-if="row.first !== row.last">–{{ row.last }}</span> ·
          {{ row.subject || "Ошибка разбора" }} · {{ row.teacher || "Преподаватель не указан" }}
          {{ row.subgroup ? "(" + row.subgroup + ")" : "" }}
        </summary>
        <p class="my-3 whitespace-pre-line rounded-input bg-main/5 p-3 text-xs">{{ row.raw }}</p>
        <p v-if="row.error" class="mb-2 text-red-500">{{ row.error }}</p>
        <div class="grid gap-3 sm:grid-cols-2">
          <label>Предмет<input v-model="row.subject" list="subject-options" required /></label>
          <label
            >Подпись преподавателя<input
              v-model="row.teacher"
              list="teacher-options"
              placeholder="Без преподавателя"
          /></label>
          <label
            >Вид занятия<select v-model="row.kind" required>
              <option v-for="(name, key) in lessonTypes" :key="key" :value="key">{{ name }}</option>
            </select></label
          >
          <label
            >Подгруппа<select v-model="row.subgroup">
              <option value="">Вся группа</option>
              <option>А</option>
              <option>Б</option>
            </select></label
          >
          <label
            >Первая пара<input v-model.number="row.first" type="number" min="1" max="8" required
          /></label>
          <label
            >Последняя пара<input
              v-model.number="row.last"
              type="number"
              :min="row.first"
              max="8"
              required
          /></label>
          <label>Аудитория<input v-model="row.room" placeholder="Дистанционно" /></label>
          <label
            >Даты без скобок<input v-model="row.rule" placeholder="01.09-01.12 к.н." required
          /></label>
        </div>
      </details>
    </template>
  </details>
</template>
<style scoped>
input,
select {
  display: block;
  width: 100%;
  margin-top: 0.25rem;
  padding: 0.65rem;
  background: var(--color-bg);
  border-radius: var(--radius-input);
  border: 1px solid color-mix(in srgb, var(--color-main) 15%, transparent);
}
</style>
