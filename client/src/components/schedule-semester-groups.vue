<script setup lang="ts">
import { computed } from "vue"
import SearchSelect from "@/components/search-select.vue"
import { ScheduleTerm } from "@/graphql/base-types"
import { useScheduledGroupIdsQuery } from "@/graphql/queries/schedule/admin.generated"
import type { UniversityGroupsQuery } from "@/graphql/queries/universities/university-groups.generated"

const props = defineProps<{
  groups: UniversityGroupsQuery["universityGroups"]
  year: number
  term: ScheduleTerm
  selectable?: boolean
}>()
const selected = defineModel<string>({ default: "" })
const { result, loading, error, refetch } = useScheduledGroupIdsQuery(
  () => ({ year: props.year, term: props.term }),
  { fetchPolicy: "no-cache" },
)
const ids = computed(() => new Set(result.value?.scheduledGroupIds))
const published = computed(() => props.groups.filter((group) => ids.value.has(group.id)))
const publishedByPrefix = computed(() => {
  const sections = new Map<string, UniversityGroupsQuery["universityGroups"]>()
  for (const group of published.value) {
    const prefix = group.title.trim().slice(0, 3).toUpperCase()
    const section = sections.get(prefix)
    if (section) section.push(group)
    else sections.set(prefix, [group])
  }
  return sections
})

function status(id: number) {
  return ids.value.has(id) ? "Расписание опубликовано" : "Расписание не загружено"
}
const options = computed(() =>
  props.groups.map(({ id, title }) => ({
    value: String(id),
    label: title,
    hint: result.value && !loading.value && !error.value ? status(id) : undefined,
  })),
)
</script>

<template>
  <div class="space-y-3 wrap-anywhere">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h3 class="font-semibold text-main">
          {{ term === ScheduleTerm.Autumn ? "Осенний" : "Весенний" }} семестр {{ year }} года
        </h3>
        <div class="mt-1 text-sm text-second" aria-live="polite">
          <p v-if="error">
            Не удалось проверить наличие расписания.
            <button type="button" class="cursor-pointer underline" @click="refetch()">
              Повторить
            </button>
          </p>
          <p v-else-if="loading || !result">Проверяем наличие расписания…</p>
          <p v-else-if="selected">{{ status(Number(selected)) }}</p>
          <p v-else-if="!published.length">Расписание ещё не опубликовано ни для одной группы</p>
          <p v-else>Групп с расписанием — {{ published.length }} из {{ groups.length }}</p>
        </div>
      </div>
      <SearchSelect
        v-if="selectable"
        v-model="selected"
        :options="options"
        label="Учебная группа"
        empty-label="Выберите группу"
        placeholder="Поиск группы…"
        clear-label="Сбросить выбор группы"
        class="w-full @xl/admin:w-64"
      />
    </div>
    <details
      v-if="!selected && !error && !loading && published.length"
      :open="selectable"
      class="glass hairline rounded-card p-4 text-sm"
    >
      <summary class="cursor-pointer font-semibold">Группы с расписанием</summary>
      <div class="mt-3 max-h-72 space-y-4 overflow-y-auto">
        <section v-for="[prefix, items] in publishedByPrefix" :key="prefix">
          <h4 class="mb-2 font-semibold text-second">{{ prefix }}</h4>
          <ul class="flex flex-wrap gap-2">
            <li v-for="group in items" :key="group.id" class="min-w-0">
              <button
                v-if="selectable"
                type="button"
                class="press focus-ring max-w-full cursor-pointer break-words rounded-input bg-accent/10 px-3 py-2 font-medium hover:bg-accent/20"
                @click="selected = String(group.id)"
              >
                {{ group.title }}
              </button>
              <span v-else class="block break-words rounded-input bg-main/5 px-3 py-2">{{
                group.title
              }}</span>
            </li>
          </ul>
        </section>
      </div>
    </details>
  </div>
</template>
