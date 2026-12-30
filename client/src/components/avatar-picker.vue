<script setup lang="ts">
import { usePanelActivity } from "@/lib/panel"
import { ref, watch } from "vue"
import { AVATAR_ACCEPT } from "@/lib/media"
import { notify } from "@/lib/notify"
import Avatar from "@/components/avatar.vue"
import NavIcon from "@/components/nav-icon.vue"

const props = withDefaults(
  defineProps<{
    label: string
    src?: string | null
    size?: "sm" | "md" | "lg"
    online?: boolean
    upload: (file: File) => Promise<void>
    remove: () => Promise<void>
  }>(),
  {
    src: null,
    size: "md",
    online: false,
  },
)

const input = ref<HTMLInputElement | null>(null)
const busy = ref(false)
const choosing = ref(false)
usePanelActivity(() => choosing.value || busy.value)
const missing = ref(false)

watch(
  () => props.src,
  () => {
    missing.value = false
  },
)

async function run(action: () => Promise<void>, success: string) {
  busy.value = true
  try {
    await action()
    notify.success(success)
  } catch (error) {
    notify.error(error instanceof Error ? error.message : "Не удалось обновить фото")
  } finally {
    busy.value = false
  }
}

function choosePhoto() {
  choosing.value = true
  input.value?.click()
}

async function handleChange(event: Event) {
  choosing.value = false
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  target.value = ""
  if (file === undefined) {
    return
  }
  await run(() => props.upload(file), "Фото обновлено")
}

async function handleDelete() {
  await run(props.remove, "Фото удалено")
}
</script>

<template>
  <div class="group relative shrink-0">
    <button
      type="button"
      class="press relative flex cursor-pointer rounded-full disabled:cursor-wait"
      aria-label="Сменить фото"
      title="Сменить фото"
      :disabled="busy"
      @click="choosePhoto"
    >
      <Avatar
        :label="label"
        :src="src"
        :size="size"
        :online="online"
        :zoom="false"
        @failed="missing = true"
      />
      <span
        class="absolute inset-0 flex items-center justify-center rounded-full bg-black/45 text-white transition-opacity duration-150"
        :class="busy ? 'opacity-100' : 'opacity-0 group-hover:opacity-100'"
      >
        <span
          v-if="busy"
          class="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white"
        />
        <NavIcon v-else name="image" :size="16" />
      </span>
    </button>
    <button
      v-if="!missing && !busy"
      type="button"
      class="absolute -top-1 -right-1 flex h-5 w-5 cursor-pointer items-center justify-center rounded-full bg-card text-second opacity-0 shadow ring-1 ring-main/10 transition-opacity duration-150 group-hover:opacity-100 focus-visible:opacity-100 hover:text-red-600 pointer-coarse:opacity-100 dark:hover:text-red-400"
      aria-label="Удалить фото"
      title="Удалить фото"
      @click="handleDelete"
    >
      <NavIcon name="cancel" :size="12" />
    </button>
    <input
      ref="input"
      type="file"
      :accept="AVATAR_ACCEPT"
      class="hidden"
      @change="handleChange"
      @cancel="choosing = false"
    />
  </div>
</template>
