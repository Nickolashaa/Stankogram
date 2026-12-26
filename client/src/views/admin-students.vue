<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { refDebounced } from "@vueuse/core"
import { apolloClient } from "@/api"
import AdminPage from "@/components/admin-page.vue"
import Button from "@/components/button.vue"
import Input from "@/components/input.vue"
import Modal from "@/components/modal.vue"
import NavIcon from "@/components/nav-icon.vue"
import UniversityGroupSelect from "@/components/university-group-select.vue"
import { EUserRole } from "@/graphql/base-types"
import { useStudentGroupUpdateMutation } from "@/graphql/mutations/auth/student-group-update.generated"
import { StudentsDocument, type StudentsQuery } from "@/graphql/queries/auth/students.generated"
import { useUniversityGroupsQuery } from "@/graphql/queries/universities/university-groups.generated"
import { fullName } from "@/lib/format"
import { notify } from "@/lib/notify"

type Student = StudentsQuery["users"]["users"][number]
const PAGE_SIZE = 20
const search = ref("")
const query = refDebounced(search, 200)
const groupFilter = ref("")
const filters = computed(() => ({
  role: EUserRole.Student,
  searchQuery: query.value.trim() || undefined,
  universityGroupId:
    groupFilter.value === ""
      ? undefined
      : groupFilter.value === "none"
        ? null
        : Number(groupFilter.value),
}))

const directory = useUniversityGroupsQuery({ fetchPolicy: "no-cache" })
const groups = computed(() => directory.result.value?.universityGroups ?? [])
const students = ref<Student[]>([])
const total = ref(0)
const loading = ref(false)
const failed = ref(false)
let request = 0

async function loadStudents(append = false) {
  const current = ++request
  loading.value = true
  failed.value = false
  try {
    const { data } = await apolloClient.query<StudentsQuery>({
      query: StudentsDocument,
      variables: {
        filters: filters.value,
        pagination: { offset: append ? students.value.length : 0, limit: PAGE_SIZE },
      },
      fetchPolicy: "no-cache",
    })
    if (current !== request) return
    students.value = append ? [...students.value, ...data.users.users] : data.users.users
    total.value = data.users.count
  } catch {
    if (current === request) failed.value = true
  } finally {
    if (current === request) loading.value = false
  }
}

watch(
  filters,
  () => {
    students.value = []
    total.value = 0
    void loadStudents()
  },
  { immediate: true },
)

const selected = ref<Student>()
const groupId = ref("")
const { mutate: updateGroup, loading: saving } = useStudentGroupUpdateMutation()

function edit(student: Student) {
  selected.value = student
  groupId.value = String(student.universityGroup?.id ?? "")
}

async function save() {
  const student = selected.value
  if (!student || saving.value) return
  try {
    const result = await updateGroup({
      userId: student.id,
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
    selected.value = undefined
    notify.success(
      updated.universityGroup ? "Учебная группа сохранена" : "Студент исключён из группы",
    )
    if (groupFilter.value === "") {
      students.value = students.value.map((row) =>
        row.id === updated.id ? { ...row, universityGroup: updated.universityGroup } : row,
      )
    } else {
      await loadStudents()
    }
  } catch {
    notify.error("Не удалось сохранить учебную группу")
  }
}
</script>

<template>
  <AdminPage
    title="Студенты"
    :total="total"
    :can-load-more="!loading && !failed && students.length < total"
    :load-more="() => loadStudents(true)"
  >
    <div class="flex flex-col gap-3 sm:flex-row">
      <label class="flex min-w-0 flex-1 flex-col gap-1">
        <span class="text-xs font-semibold tracking-wider text-second uppercase">Поиск</span>
        <Input v-model="search" placeholder="ФИО или email" autofocus />
      </label>
      <div class="flex flex-col gap-1 sm:w-64">
        <span class="text-xs font-semibold tracking-wider text-second uppercase">Группа</span>
        <UniversityGroupSelect v-model="groupFilter" :groups="groups" filter />
      </div>
    </div>

    <p v-if="directory.error.value" class="text-sm text-second">
      Не удалось загрузить учебные группы.
      <button class="cursor-pointer underline" @click="directory.refetch()">Повторить</button>
    </p>
    <div class="glass hairline shadow-card rounded-card @container">
      <table class="w-full table-fixed text-left text-[15px]">
        <thead class="@max-xl:hidden">
          <tr class="hairline-b text-xs tracking-wider text-second uppercase">
            <th class="w-20 px-5 py-3 font-medium">ID</th>
            <th class="px-5 py-3 font-medium">Студент</th>
            <th class="w-[36%] px-5 py-3 font-medium">Учебная группа</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="student in students"
            :key="student.id"
            class="group hairline-b cursor-pointer text-main transition-colors last:border-0 hover:bg-main/5 [overflow-wrap:anywhere] @max-xl:grid @max-xl:gap-1 @max-xl:px-4 @max-xl:py-3 @xl:[&>td]:px-5 @xl:[&>td]:py-3"
            @click="edit(student)"
          >
            <td class="text-second @max-xl:hidden">{{ student.id }}</td>
            <td>
              <span class="font-medium">{{ fullName(student) }}</span>
              <span class="mt-0.5 block text-sm text-second">{{ student.email }}</span>
            </td>
            <td>
              <button
                type="button"
                :aria-label="'Изменить группу — ' + fullName(student)"
                class="focus-ring flex w-full cursor-pointer items-center justify-between gap-2 text-left @max-xl:pt-2"
              >
                <span v-if="student.universityGroup" class="font-medium">{{
                  student.universityGroup.title
                }}</span>
                <span v-else class="text-second">Без группы</span>
                <NavIcon name="edit" :size="16" class="text-second group-hover:text-accent" />
              </button>
            </td>
          </tr>
          <tr v-if="!students.length && !failed">
            <td colspan="3" class="px-5 py-8 text-center text-sm text-second">
              {{ loading ? "Загрузка…" : "Студенты не найдены" }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-if="failed" class="text-center text-sm text-second">
      Не удалось загрузить студентов.
      <button class="cursor-pointer underline" @click="loadStudents(!!students.length)">
        Повторить
      </button>
    </p>

    <Modal :open="!!selected" @close="!saving && (selected = undefined)">
      <form
        v-if="selected"
        class="glass-strong hairline shadow-float flex max-h-[calc(100dvh-2rem)] w-full max-w-md animate-pop flex-col gap-4 overflow-y-auto rounded-card p-5 sm:p-8 [@media(min-height:660px)]:overflow-visible"
        @submit.prevent="save"
      >
        <h2 class="text-xl font-semibold tracking-tight text-main">Учебная группа</h2>
        <div class="[overflow-wrap:anywhere]">
          <p class="font-medium text-main">{{ fullName(selected) }}</p>
          <p class="text-sm text-second">{{ selected.email }}</p>
        </div>
        <fieldset :disabled="saving || !directory.result.value" class="min-w-0">
          <UniversityGroupSelect v-model="groupId" :groups="groups" />
        </fieldset>
        <p v-if="directory.error.value" class="text-sm text-second">
          Не удалось загрузить группы.
          <button type="button" class="underline" @click="directory.refetch()">Повторить</button>
        </p>
        <p v-else-if="directory.loading.value" class="text-sm text-second">Загрузка групп…</p>
        <p v-else-if="!groups.length" class="text-sm text-second">
          Сначала создайте группу в разделе
          <RouterLink to="/admin/groups" class="underline">«Учебные чаты»</RouterLink>.
        </p>
        <p v-else-if="selected.universityGroup" class="text-sm text-second">
          При смене или снятии группы студент покинет чат и очереди группы «{{
            selected.universityGroup.title
          }}».
        </p>
        <p v-else class="text-sm text-second">
          Начните вводить название группы и выберите её из списка. Студент войдёт в чат группы.
        </p>
        <div class="flex flex-wrap gap-2">
          <Button
            variant="ghost"
            class="flex-1"
            icon="cancel"
            :short-mode="false"
            :disabled="saving"
            @click="selected = undefined"
            >Отмена</Button
          >
          <Button
            type="submit"
            class="flex-[2]"
            icon="save"
            :short-mode="false"
            :disabled="
              saving ||
              !directory.result.value ||
              groupId === String(selected.universityGroup?.id ?? '')
            "
            >Сохранить</Button
          >
        </div>
      </form>
    </Modal>
  </AdminPage>
</template>
