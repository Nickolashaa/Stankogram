<script setup lang="ts">
import { computed, nextTick, ref, useId, useTemplateRef } from "vue"
import NavIcon from "@/components/nav-icon.vue"

type Option = {
  value: string
  label: string
  hint?: string
}

const model = defineModel<string>({ required: true })
const props = defineProps<{
  options: Option[]
  label: string
  placeholder: string
  emptyLabel?: string
  clearLabel?: string
  allowCustom?: boolean
  required?: boolean
  maxlength?: number
}>()

const listId = useId()
const input = useTemplateRef("input")
const list = useTemplateRef("list")
const query = ref<string | null>(null)
const active = ref(-1)

const selectedLabel = computed(() => {
  if (props.allowCustom) return model.value
  return props.options.find((item) => item.value === model.value)?.label ?? ""
})
const open = computed(() => !!query.value?.trim())
const results = computed(() => {
  const term = query.value?.trim().toLowerCase()
  if (!term) return []
  return props.options.filter((item) => item.label.toLowerCase().includes(term))
})

function search(event: Event) {
  const value = (event.target as HTMLInputElement).value
  query.value = value
  active.value = -1
  if (props.allowCustom) model.value = value
  nextTick(() => {
    if (!list.value) return
    list.value.scrollTop = 0
    list.value.scrollIntoView({ block: "nearest" })
  })
}

function choose(value: string) {
  model.value = value
  input.value?.blur()
}

function handleKey(event: KeyboardEvent) {
  if (event.isComposing) return
  if (event.key === "Escape" && query.value !== null) {
    event.stopPropagation()
    event.preventDefault()
    input.value?.blur()
    return
  }
  if (!open.value) return
  if (event.key === "Enter") {
    event.preventDefault()
    const option =
      results.value[active.value] ??
      (!props.allowCustom && results.value.length === 1 ? results.value[0] : undefined)
    if (option) choose(option.value)
    else if (props.allowCustom) input.value?.blur()
    return
  }
  if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return
  event.preventDefault()
  const count = results.value.length
  if (!count) return
  active.value =
    event.key === "ArrowDown"
      ? (active.value + 1) % count
      : active.value <= 0
        ? count - 1
        : active.value - 1
  list.value?.children[active.value]?.scrollIntoView({ block: "nearest" })
}
</script>

<template>
  <div class="relative min-w-0">
    <input
      ref="input"
      role="combobox"
      autocomplete="off"
      aria-autocomplete="list"
      :aria-label="label"
      :aria-expanded="open"
      :aria-controls="open ? listId : undefined"
      :aria-activedescendant="open && results[active] ? listId + '-' + active : undefined"
      :required="required"
      :maxlength="maxlength"
      :value="query ?? selectedLabel"
      :title="query === null ? selectedLabel : undefined"
      :placeholder="query === null && emptyLabel ? emptyLabel : placeholder"
      class="glass-field hairline h-12 w-full rounded-input pl-4 pr-10 text-[15px] text-main placeholder:text-second/80 outline-none hover:border-main/20 focus-glow"
      @focus="!allowCustom && (query = '')"
      @input="search"
      @blur="query = null"
      @keydown="handleKey"
    />
    <button
      v-if="clearLabel && model && !query"
      type="button"
      class="focus-ring absolute inset-y-0 right-1 grid w-9 cursor-pointer place-items-center rounded-input text-second hover:text-main"
      :aria-label="clearLabel"
      :title="clearLabel"
      @click="choose('')"
    >
      <NavIcon name="cancel" :size="17" />
    </button>
    <NavIcon
      v-else
      name="chevron-down"
      :size="16"
      class="pointer-events-none absolute top-1/2 right-3 -translate-y-1/2 text-second"
    />
    <ul
      v-if="open"
      :id="listId"
      ref="list"
      role="listbox"
      :aria-label="label"
      class="hairline shadow-float absolute inset-x-0 top-full z-30 mt-1 max-h-[min(14rem,40dvh)] overflow-y-auto overscroll-contain rounded-input bg-bg p-1 text-sm font-medium text-main"
      @mousedown.prevent
    >
      <li
        v-for="(item, index) in results"
        :id="listId + '-' + index"
        :key="item.value"
        role="option"
        :aria-selected="item.value === model"
        class="cursor-pointer rounded-lg px-3 py-2.5 [overflow-wrap:anywhere] hover:bg-main/5"
        :class="{ 'bg-accent/12': active === index }"
        @click="choose(item.value)"
      >
        {{ item.label }}
        <small v-if="item.hint" class="block text-accent">{{ item.hint }}</small>
      </li>
      <li v-if="!results.length" role="presentation" class="px-3 py-2.5 text-second">
        {{ allowCustom ? "Новое значение" : "Ничего не найдено" }}
      </li>
    </ul>
  </div>
</template>
