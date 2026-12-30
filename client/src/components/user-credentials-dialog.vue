<script setup lang="ts">
import { useClipboard } from "@vueuse/core"
import Button from "@/components/button.vue"
import { buildInviteText } from "@/lib/invite"
import { notify } from "@/lib/notify"

const props = withDefaults(
  defineProps<{
    open: boolean
    email: string
    password: string
    title?: string
  }>(),
  { title: "Пользователь создан" },
)

const emit = defineEmits<{
  close: []
}>()

const { copy, isSupported } = useClipboard()

async function copyInvite() {
  await copy(buildInviteText(props.email, props.password))
  notify.success("Приглашение скопировано")
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-50 flex animate-appear items-start justify-center bg-black/45 p-4 backdrop-blur-sm sm:items-center"
      @click.self="emit('close')"
    >
      <div
        class="glass-strong hairline shadow-float flex max-h-[calc(100dvh-2rem)] overflow-y-auto [&>*]:shrink-0 w-full max-w-md animate-pop flex-col gap-4 rounded-card p-5 sm:p-8"
      >
        <h2 class="m-0 text-xl font-semibold tracking-tight text-main">{{ title }}</h2>

        <p class="m-0 text-sm text-second">
          Пароль показывается один раз. Кнопка ниже копирует готовое приглашение со ссылкой на сайт
          — отправьте его сотруднику.
        </p>

        <div class="glass-field hairline flex flex-col gap-3 rounded-input px-4 py-3">
          <div class="flex flex-col gap-1">
            <span class="text-xs font-semibold tracking-wider text-second uppercase">Почта</span>
            <span class="font-mono text-[15px] break-all text-main">{{ email }}</span>
          </div>
          <div class="flex flex-col gap-1">
            <span class="text-xs font-semibold tracking-wider text-second uppercase">Пароль</span>
            <span class="font-mono text-[15px] break-all text-main">{{ password }}</span>
          </div>
        </div>

        <div class="mt-2 flex flex-col min-[420px]:flex-row gap-2">
          <Button
            v-if="isSupported"
            variant="soft"
            icon="save"
            :short-mode="false"
            class="flex-1"
            @click="copyInvite"
          >
            Скопировать приглашение
          </Button>
          <Button icon="cancel" :short-mode="false" class="flex-1" @click="emit('close')">
            Готово
          </Button>
        </div>
      </div>
    </div>
  </Teleport>
</template>
