<script setup lang="ts">
import { ref } from "vue"
import Button from "@/components/button.vue"
import Modal from "@/components/modal.vue"
import UniversityGroupSelect from "@/components/university-group-select.vue"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import { useStudentGroupUpdateMutation } from "@/graphql/mutations/auth/student-group-update.generated"
import type { UniversityGroupsQuery } from "@/graphql/queries/universities/university-groups.generated"
import { fullName } from "@/lib/format"
import { notify } from "@/lib/notify"

const props = defineProps<{
  student: UserFieldsFragment
  groups: UniversityGroupsQuery["universityGroups"]
  loading: boolean
  failed: boolean
}>()
const emit = defineEmits<{
  close: []
  retry: []
  saved: [id: number, group: UserFieldsFragment["universityGroup"]]
}>()
const groupId = ref(String(props.student.universityGroup?.id ?? ""))
const { mutate: updateGroup, loading: saving } = useStudentGroupUpdateMutation()

async function save() {
  if (saving.value || props.loading || props.failed) return
  try {
    const result = await updateGroup({
      userId: props.student.id,
      groupId: groupId.value === "" ? null : Number(groupId.value),
    })
    const updated = result?.data?.studentGroupUpdate
    if (updated?.__typename !== "User") {
      notify.error(
        updated?.__typename === "InvalidInputError"
          ? updated.message
          : "Не удалось изменить группу. Обновите список и попробуйте ещё раз",
      )
      return
    }
    notify.success(
      updated.universityGroup ? "Учебная группа сохранена" : "Студент исключён из группы",
    )
    emit("saved", updated.id, updated.universityGroup)
  } catch {
    notify.error("Не удалось сохранить учебную группу")
  }
}
</script>

<template>
  <Modal open @close="!saving && emit('close')">
    <form
      class="glass-strong hairline shadow-float flex max-h-[calc(100dvh-2rem)] w-full max-w-md animate-pop flex-col gap-4 overflow-y-auto rounded-card p-5 sm:p-8 wrap-anywhere [&>*]:shrink-0"
      @submit.prevent="save"
    >
      <h2 class="text-xl font-semibold tracking-tight text-main">Учебная группа</h2>
      <div class="[overflow-wrap:anywhere]">
        <p class="font-medium text-main">{{ fullName(student) }}</p>
        <p class="text-sm text-second">{{ student.email }}</p>
      </div>
      <fieldset :disabled="saving || loading || failed" class="min-w-0">
        <UniversityGroupSelect v-model="groupId" :groups="groups" />
      </fieldset>
      <p v-if="failed" class="text-sm text-second">
        Не удалось загрузить группы.
        <button type="button" class="underline" @click="emit('retry')">Повторить</button>
      </p>
      <p v-else-if="loading" class="text-sm text-second">Загрузка групп…</p>
      <p v-else-if="!groups.length" class="text-sm text-second">
        Сначала создайте группу в разделе
        <RouterLink to="/admin/groups" class="underline">«Учебные чаты»</RouterLink>.
      </p>
      <p v-else-if="student.universityGroup" class="text-sm text-second">
        При смене или снятии группы студент покинет чат и очереди группы «{{
          student.universityGroup.title
        }}».
      </p>
      <p v-else class="text-sm text-second">
        Начните вводить название группы и выберите её из списка. Студент войдёт в чат группы.
      </p>
      <div class="flex flex-wrap flex-col min-[420px]:flex-row gap-2">
        <Button
          variant="ghost"
          class="flex-1"
          icon="cancel"
          :short-mode="false"
          :disabled="saving"
          @click="emit('close')"
          >Отмена</Button
        >
        <Button
          type="submit"
          class="flex-[2]"
          icon="save"
          :short-mode="false"
          :disabled="
            saving || loading || failed || groupId === String(student.universityGroup?.id ?? '')
          "
          >Сохранить</Button
        >
      </div>
    </form>
  </Modal>
</template>
