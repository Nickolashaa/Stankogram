<script setup lang="ts">
import { computed } from "vue"
import SearchSelect from "@/components/search-select.vue"
import { lessonTypes } from "@/lib/schedule"
import type { ScheduleReportFragment } from "@/graphql/mutations/schedule/import.generated"
import type { ScheduleDirectoryQuery } from "@/graphql/queries/schedule/admin.generated"

const files = defineModel<ScheduleReportFragment["files"]>({ required: true })
const props = defineProps<{ directory: ScheduleDirectoryQuery; report: ScheduleReportFragment }>()

function options(names: string[]) {
  return [...new Set(names)].filter(Boolean).map((name) => ({ value: name, label: name }))
}

const groups = computed(() => options(props.directory.universityGroups.map((g) => g.title)))
const subjects = computed(() =>
  options([...props.directory.scheduleSubjects, ...props.report.newSubjects]),
)
const teachers = computed(() =>
  options([...props.directory.scheduleTeachers, ...props.report.teachers].map((t) => t.name)),
)
const days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб"]
</script>

<template>
  <details
    v-for="file in files"
    :key="file.fileId"
    class="@container/record hairline rounded-input p-3 text-sm"
    :open="!!file.errors.length"
  >
    <summary class="cursor-pointer break-words font-semibold">
      {{ file.filename }} · {{ file.records.length }} записей
    </summary>
    <p v-if="!file.records.length" class="mt-2">Отмените импорт и замените файл.</p>
    <template v-else>
      <div class="my-4">
        Учебная группа
        <SearchSelect
          v-model.trim="file.group"
          :options="groups"
          class="mt-1"
          label="Учебная группа"
          placeholder="Название группы…"
          :maxlength="100"
          allow-custom
          required
        />
      </div>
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
        <div class="grid grid-cols-1 gap-3 @lg/record:grid-cols-2">
          <div class="min-w-0">
            Предмет
            <SearchSelect
              v-model="row.subject"
              :options="subjects"
              class="mt-1"
              label="Предмет"
              placeholder="Название предмета…"
              allow-custom
              required
            />
          </div>
          <div class="min-w-0">
            Подпись преподавателя
            <SearchSelect
              v-model="row.teacher"
              :options="teachers"
              class="mt-1"
              label="Подпись преподавателя"
              placeholder="Без преподавателя"
              allow-custom
            />
          </div>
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
  min-width: 0;
  margin-top: 0.25rem;
  padding: 0.65rem;
  background: var(--color-bg);
  border-radius: var(--radius-input);
  border: 1px solid color-mix(in srgb, var(--color-main) 15%, transparent);
}
</style>
