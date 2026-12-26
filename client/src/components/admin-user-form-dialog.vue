<script setup lang="ts">
import { ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useUserStore } from "@/stores/users"
import { notify } from "@/lib/notify"
import Input from "@/components/input.vue"
import Select from "@/components/select.vue"
import UniversityGroupSelect from "@/components/university-group-select.vue"
import Button from "@/components/button.vue"
import { EUserRole, type UserIn } from "@/graphql/base-types"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"

const props = defineProps<{
  open: boolean
  title: string
  initialUser?: UserFieldsFragment | null
  submitting?: boolean
}>()

const emit = defineEmits<{
  close: []
  submit: [data: UserIn]
}>()

const name = ref("")
const surname = ref("")
const patronymic = ref("")
const email = ref("")
const role = ref<EUserRole>(EUserRole.Student)
const isAdmin = ref(false)
const universityGroupId = ref("")

const userStore = useUserStore()
const { universityGroups } = storeToRefs(userStore)

watch(
  () => props.open,
  (isOpen) => {
    if (!isOpen) {
      return
    }
    name.value = props.initialUser?.name ?? ""
    surname.value = props.initialUser?.surname ?? ""
    patronymic.value = props.initialUser?.patronymic ?? ""
    email.value = props.initialUser?.email ?? ""
    role.value = props.initialUser?.role ?? EUserRole.Student
    isAdmin.value = props.initialUser?.isAdmin ?? false
    universityGroupId.value = String(props.initialUser?.universityGroup?.id ?? "")
    userStore.fetchUniversityGroups().catch(() => {
      notify.error("Не удалось загрузить учебные группы")
    })
  },
  { immediate: true },
)

function handleClose() {
  emit("close")
}

function handleSubmit() {
  emit("submit", {
    name: name.value,
    surname: surname.value,
    patronymic: patronymic.value.trim() === "" ? null : patronymic.value,
    email: email.value,
    role: role.value,
    isAdmin: isAdmin.value,
    universityGroupId:
      role.value === EUserRole.Student && universityGroupId.value !== ""
        ? Number(universityGroupId.value)
        : null,
  })
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-50 flex animate-appear items-start justify-center bg-black/45 p-4 backdrop-blur-sm sm:items-center"
      @click.self="handleClose"
    >
      <form
        class="glass-strong hairline shadow-float flex max-h-[calc(100dvh-2rem)] w-full max-w-md animate-pop flex-col gap-4 overflow-y-auto rounded-card p-5 sm:max-h-[85vh] sm:p-8"
        @submit.prevent="handleSubmit"
      >
        <h2 class="m-0 text-xl font-semibold tracking-tight text-main">{{ title }}</h2>

        <Input placeholder="Фамилия" v-model="surname" />
        <Input placeholder="Имя" v-model="name" />
        <Input placeholder="Отчество" v-model="patronymic" />
        <Input placeholder="Email" type="email" v-model="email" />

        <Select v-model="role">
          <option value="STUDENT">Студент</option>
          <option value="TEACHER">Преподаватель</option>
        </Select>

        <UniversityGroupSelect
          v-if="role === EUserRole.Student"
          v-model="universityGroupId"
          :groups="universityGroups"
        />

        <label
          class="press glass-field hairline flex cursor-pointer items-center gap-3 rounded-input px-4 py-3 text-[15px] text-main hover:border-accent/40"
        >
          <input type="checkbox" v-model="isAdmin" class="h-4.5 w-4.5 accent-accent" />
          Права администратора
        </label>

        <div class="mt-2 flex gap-2">
          <Button
            type="button"
            variant="ghost"
            class="flex-1"
            icon="cancel"
            :short-mode="false"
            @click="handleClose"
          >
            Отмена
          </Button>
          <Button
            type="submit"
            class="flex-[2]"
            icon="save"
            :short-mode="false"
            :disabled="submitting"
          >
            Сохранить
          </Button>
        </div>
      </form>
    </div>
  </Teleport>
</template>
