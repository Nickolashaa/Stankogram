<script setup lang="ts">
import { computed } from "vue"
import SearchSelect from "@/components/search-select.vue"
import type { UniversityGroupsQuery } from "@/graphql/queries/universities/university-groups.generated"

const model = defineModel<string>({ required: true })
const props = defineProps<{
  groups: UniversityGroupsQuery["universityGroups"]
  filter?: boolean
  required?: boolean
}>()
const options = computed(() => {
  const groups = props.groups.map(({ id, title }) => ({ value: String(id), label: title }))
  if (props.filter) groups.unshift({ value: "none", label: "Без группы" })
  return groups
})
</script>

<template>
  <SearchSelect
    v-model="model"
    :options="options"
    label="Учебная группа"
    placeholder="Поиск группы…"
    :empty-label="filter ? 'Все группы' : 'Без учебной группы'"
    :clear-label="
      required ? undefined : filter ? 'Сбросить фильтр группы' : 'Убрать учебную группу'
    "
  />
</template>
