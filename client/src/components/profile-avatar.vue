<script setup lang="ts">
import { ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useAuthStore } from "@/stores/auth"
import { initials } from "@/lib/format"
import { AVATAR_ACCEPT } from "@/lib/media"
import { notify } from "@/lib/notify"
import Avatar from "@/components/avatar.vue"
import NavIcon from "@/components/nav-icon.vue"

withDefaults(
  defineProps<{
    size?: "sm" | "md" | "lg"
  }>(),
  {
    size: "md",
  },
)

const authStore = useAuthStore()
const { user } = storeToRefs(authStore)

const input = ref<HTMLInputElement | null>(null)
const busy = ref(false)
const missing = ref(false)

watch(
  () => user.value?.avatarUrl,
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

async function handleChange(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  target.value = ""
  if (file === undefined) {
    return
  }
  await run(() => authStore.updateAvatar(file), "Фото обновлено")
}

async function handleDelete() {
  await run(() => authStore.deleteAvatar(), "Фото удалено")
}
</script>

<template>
  <div v-if="user" class="group relative shrink-0">
    <button
      type="button"
      class="press relative flex cursor-pointer rounded-full disabled:cursor-wait"
      aria-label="Сменить фото"
      title="Сменить фото"
      :disabled="busy"
      @click="input?.click()"
    >
      <Avatar :label="initials(user)" :src="user.avatarUrl" :size="size" @failed="missing = true" />
      <span
        class="absolute inset-0 flex items-center justify-center rounded-full bg-black/45 text-white transition-opacity duration-200"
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
      class="absolute -top-1 -right-1 flex h-5 w-5 cursor-pointer items-center justify-center rounded-full bg-card text-second opacity-0 shadow ring-1 ring-main/10 transition-opacity duration-200 group-hover:opacity-100 hover:text-red-600 pointer-coarse:opacity-100 dark:hover:text-red-400"
      aria-label="Удалить фото"
      title="Удалить фото"
      @click="handleDelete"
    >
      <NavIcon name="cancel" :size="12" />
    </button>
    <input ref="input" type="file" :accept="AVATAR_ACCEPT" class="hidden" @change="handleChange" />
  </div>
</template>
