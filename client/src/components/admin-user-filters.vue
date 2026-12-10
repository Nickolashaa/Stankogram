<script setup lang="ts">
import { onMounted } from "vue"
import { storeToRefs } from "pinia"
import { useUserStore } from "@/stores/users"
import { notify } from "@/lib/notify"
import Input from "@/components/input.vue"
import Select from "@/components/select.vue"
import type { EUserRole } from "@/graphql/base-types"

const search = defineModel<string>("search", { default: "" })
const role = defineModel<"" | EUserRole>("role", { default: "" })
const isAdmin = defineModel<"" | "true" | "false">("isAdmin", { default: "" })
const isBlocked = defineModel<"" | "true" | "false">("isBlocked", { default: "" })
const universityGroup = defineModel<string>("universityGroup", { default: "" })

const userStore = useUserStore()
const { universityGroups } = storeToRefs(userStore)

onMounted(() => {
  userStore.fetchUniversityGroups().catch(() => {
    notify.error("Не удалось загрузить учебные группы")
  })
})
</script>

<template>
  <div class="flex flex-wrap items-end gap-3">
    <div class="flex min-w-[240px] flex-1 flex-col gap-1">
      <label class="text-xs font-semibold tracking-wider text-second uppercase">Поиск</label>
      <Input v-model="search" placeholder="Имя, фамилия, email..." autofocus />
    </div>
    <div class="flex w-48 flex-col gap-1">
      <label class="text-xs font-semibold tracking-wider text-second uppercase">Роль</label>
      <Select v-model="role">
        <option value="">Все роли</option>
        <option value="STUDENT">Студент</option>
        <option value="TEACHER">Преподаватель</option>
      </Select>
    </div>
    <div class="flex w-48 flex-col gap-1">
      <label class="text-xs font-semibold tracking-wider text-second uppercase">Админ</label>
      <Select v-model="isAdmin">
        <option value="">Все</option>
        <option value="true">Да</option>
        <option value="false">Нет</option>
      </Select>
    </div>
    <div class="flex w-48 flex-col gap-1">
      <label class="text-xs font-semibold tracking-wider text-second uppercase">Группа</label>
      <Select v-model="universityGroup">
        <option value="">Все группы</option>
        <option value="none">Без группы</option>
        <option v-for="group in universityGroups" :key="group.id" :value="String(group.id)">
          {{ group.title }}
        </option>
      </Select>
    </div>
    <div class="flex w-48 flex-col gap-1">
      <label class="text-xs font-semibold tracking-wider text-second uppercase">Статус</label>
      <Select v-model="isBlocked">
        <option value="">Все</option>
        <option value="false">Активные</option>
        <option value="true">Заблокированные</option>
      </Select>
    </div>
  </div>
</template>
