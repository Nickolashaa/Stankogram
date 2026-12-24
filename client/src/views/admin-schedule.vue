<script setup lang="ts">
import { computed, ref } from "vue"
import AdminPage from "@/components/admin-page.vue"
import Button from "@/components/button.vue"
import NavIcon from "@/components/nav-icon.vue"
import ScheduleSummary from "@/components/schedule-summary.vue"
import ScheduleCorrections from "@/components/schedule-corrections.vue"
import ScheduleTeacherSelect from "@/components/schedule-teacher-select.vue"
import { mutateWithFile } from "@/api/upload"
import { ScheduleTerm } from "@/graphql/base-types"
import {
  useScheduleDirectoryQuery,
  useScheduleImportHistoryQuery,
} from "@/graphql/queries/schedule/admin.generated"
import {
  ScheduleImportPreviewDocument,
  type ScheduleImportPreviewMutation,
  type ScheduleReportFragment,
  type RecordCorrection,
  useScheduleImportReviewMutation,
  useScheduleImportConfirmMutation,
  useScheduleImportCancelMutation,
  useScheduleTeacherLinkMutation,
} from "@/graphql/mutations/schedule/import.generated"
import { moscowNow } from "@/lib/schedule"
import { notify } from "@/lib/notify"

const tabs = ["Импорт", "Справочники", "История"]
const tab = ref(0)
const offset = ref(0)
const {
  result: directory,
  refetch,
  error: directoryError,
} = useScheduleDirectoryQuery({ fetchPolicy: "no-cache" })
const {
  result: history,
  loading: loadingHistory,
  error: historyError,
} = useScheduleImportHistoryQuery(
  () => ({ offset: offset.value }),
  () => ({ enabled: tab.value === 2, fetchPolicy: "no-cache" }),
)
const { mutate: review } = useScheduleImportReviewMutation({ fetchPolicy: "no-cache" })
const { mutate: confirm } = useScheduleImportConfirmMutation({ fetchPolicy: "no-cache" })
const { mutate: cancel } = useScheduleImportCancelMutation()
const { mutate: link } = useScheduleTeacherLinkMutation()
const today = moscowNow().day
const year = ref(Number(today.slice(0, 4)))
const term = ref(Number(today.slice(5, 7)) >= 8 ? ScheduleTerm.Autumn : ScheduleTerm.Spring)
const uploads = ref<File[]>([])
const report = ref<ScheduleReportFragment>()
const files = ref<ScheduleReportFragment["files"]>([])
const teachers = ref<ScheduleReportFragment["teachers"]>([])
const busy = ref(false)
const dragging = ref(false)
const published = ref(false)
const approveCreation = ref(false)
const approveRemoval = ref(false)
const acceptConflicts = ref(false)
const dirty = computed(
  () =>
    JSON.stringify(files.value) !== JSON.stringify(report.value?.files) ||
    JSON.stringify(teachers.value) !== JSON.stringify(report.value?.teachers),
)
const creates = computed(
  () =>
    report.value &&
    (report.value.newGroups.length + report.value.newSubjects.length > 0 ||
      report.value.teachers.some((t) => t.id === null)),
)
const removes = computed(() => report.value?.files.some((f) => f.removed))
const conflicts = computed(() => report.value?.files.some((f) => f.conflicts.length))
const errors = computed(() => report.value?.files.some((f) => f.errors.length))
const blocked = computed(
  () =>
    dirty.value ||
    errors.value ||
    (creates.value && !approveCreation.value) ||
    (removes.value && !approveRemoval.value) ||
    (conflicts.value && !acceptConflicts.value),
)
const limits = computed(() => directory.value?.scheduleLimits)

function addFiles(list?: FileList | null) {
  dragging.value = false
  if (!list || !limits.value) return
  const files = [...uploads.value, ...list]
  if (
    files.length > limits.value.maxFiles ||
    files.some((f) => !f.name.toLowerCase().endsWith(".pdf") || f.size > limits.value!.maxFileSize)
  ) {
    notify.error("Проверьте формат, количество и размер файлов")
    return
  }
  uploads.value = files
}
function chooseFiles(event: Event) {
  const input = event.target as HTMLInputElement
  addFiles(input.files)
  input.value = ""
}

function setReport(value: ScheduleReportFragment) {
  report.value = value
  files.value = JSON.parse(JSON.stringify(value.files))
  teachers.value = value.teachers.map((t) => ({ ...t }))
  approveCreation.value = approveRemoval.value = acceptConflicts.value = false
}
function reset() {
  uploads.value = []
  files.value = []
  teachers.value = []
  report.value = undefined
  published.value = false
}

async function run(action: () => Promise<void>) {
  if (busy.value) return
  busy.value = true
  try {
    await action()
  } catch (error) {
    notify.error(error instanceof Error ? error.message : "Не удалось выполнить действие")
  } finally {
    busy.value = false
  }
}
function preview() {
  void run(async () => {
    const result = await mutateWithFile<ScheduleImportPreviewMutation>(
      ScheduleImportPreviewDocument,
      uploads.value,
      { year: year.value, term: term.value },
    )
    setReport(result.scheduleImportPreview)
  })
}
function recheck() {
  void run(async () => {
    const draft = report.value
    if (!draft) return
    const edits: RecordCorrection[] = []
    files.value.forEach((f, i) =>
      f.records.forEach((r, index) => {
        if (JSON.stringify(r) === JSON.stringify(draft.files[i]?.records[index])) return
        const { first, last, subject, teacher, kind, subgroup, room, rule } = r
        edits.push({
          fileId: f.fileId,
          index,
          first,
          last,
          subject,
          teacher,
          kind,
          subgroup,
          room,
          rule,
        })
      }),
    )
    const result = await review({
      id: draft.id,
      revision: draft.revision,
      groups: files.value.map(({ fileId, group }) => ({ fileId, group })),
      edits,
      teachers: teachers.value.map(({ name, userId }) => ({ name, userId })),
    })
    if (result?.data) {
      setReport(result.data.scheduleImportReview)
      notify.info(errors.value ? "Остались ошибки. Проверьте записи" : "Отчёт обновлён")
    }
  })
}
function publish() {
  void run(async () => {
    if (!report.value || blocked.value) return
    const result = await confirm({
      id: report.value.id,
      revision: report.value.revision,
      approveCreation: approveCreation.value,
      approveRemoval: approveRemoval.value,
      acceptConflicts: acceptConflicts.value,
    })
    if (result?.data) {
      setReport(result.data.scheduleImportConfirm)
      published.value = true
      offset.value = 0
      notify.success("Расписание опубликовано")
      await refetch()
    }
  })
}
function discard() {
  void run(async () => {
    if (!report.value) return
    await cancel({ id: report.value.id, revision: report.value.revision })
    reset()
    offset.value = 0
  })
}
function changeLink(id: number | null, userId: number | null) {
  void run(async () => {
    if (id === null) return
    try {
      await link({ id, userId })
      notify.success("Привязка сохранена")
    } finally {
      await refetch()
    }
  })
}
function fileDetails(index: number) {
  const file = report.value?.files[index]
  if (!file || !report.value) return ""
  const subjects = new Set(
    file.records.map((r) => r.subject).filter((name) => report.value?.newSubjects.includes(name)),
  )
  const teachers = report.value.teachers.filter((t) =>
    file.records.some((r) => r.teacher === t.name),
  )
  const unlinked = teachers.filter((t) => t.userId === null)
  return [
    file.groupId === null && file.group ? "Будут созданы группа и чат" : "",
    subjects.size ? "Новые предметы — " + [...subjects].join(", ") : "",
    "Привязано преподавателей — " + (teachers.length - unlinked.length) + " из " + teachers.length,
    unlinked.length ? "Без аккаунта — " + unlinked.map((t) => t.name).join(", ") : "",
  ]
    .filter(Boolean)
    .join(" · ")
}
</script>

<template>
  <AdminPage title="Расписание">
    <div class="flex flex-wrap gap-1">
      <button
        v-for="(label, i) in tabs"
        :key="label"
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-sm font-medium"
        :class="i === tab ? 'pill-active' : 'pill-idle'"
        :aria-pressed="i === tab"
        @click="tab = i"
      >
        {{ label }}
      </button>
    </div>
    <p v-if="directoryError">
      Не удалось загрузить справочники.
      <button class="underline" @click="refetch()">Повторить</button>
    </p>
    <p v-else-if="!directory">Загрузка…</p>
    <fieldset v-else-if="tab === 0" :disabled="busy" class="min-w-0 space-y-4">
      <form v-if="!report" class="panel" @submit.prevent="preview">
        <h2>1. Загрузка расписаний групп</h2>
        <div class="grid grid-cols-2 gap-3 text-sm">
          <label
            >Год<input
              v-model.number="year"
              type="number"
              min="1"
              max="9999"
              required
              class="field"
          /></label>
          <label
            >Семестр<select v-model="term" class="field">
              <option :value="ScheduleTerm.Autumn">Осенний</option>
              <option :value="ScheduleTerm.Spring">Весенний</option>
            </select></label
          >
        </div>
        <label
          class="relative flex cursor-pointer flex-col items-center gap-2 rounded-input border-2 border-dashed border-accent/50 px-3 py-9 text-center focus-within:ring-2 focus-within:ring-accent"
          :class="dragging ? 'bg-accent/15' : 'bg-accent/5'"
          @dragover.prevent="dragging = true"
          @dragleave.prevent="dragging = false"
          @drop.prevent="addFiles($event.dataTransfer?.files)"
        >
          <NavIcon name="upload" :size="30" class="text-accent" />
          <span class="font-semibold">Выберите PDF или перетащите их сюда</span>
          <span v-if="limits" class="text-sm text-second"
            >До {{ limits.maxFiles }} файлов по {{ limits.maxFileSize / 1048576 }} МБ с текстовым
            слоем</span
          >
          <input
            type="file"
            multiple
            accept=".pdf,application/pdf"
            class="sr-only"
            @change="chooseFiles"
          />
        </label>
        <ul v-if="uploads.length" class="max-h-56 divide-y divide-main/10 overflow-y-auto">
          <li
            v-for="(file, i) in uploads"
            :key="i"
            class="flex items-center justify-between gap-2 py-1 text-sm"
          >
            <span class="break-all">{{ file.name }}</span
            ><Button
              variant="ghost"
              icon="cancel"
              :aria-label="'Убрать ' + file.name"
              @click="uploads.splice(i, 1)"
            />
          </li>
        </ul>
        <p class="text-sm text-second">
          На этапе проверки сохраняется только черновик. Для обновления загрузите полное расписание
          группы за семестр.
        </p>
        <Button
          type="submit"
          icon="upload"
          :short-mode="false"
          :disabled="busy || !uploads.length"
          >{{ busy ? "Разбираем PDF…" : "Проверить файлы" }}</Button
        >
      </form>
      <template v-else>
        <section class="panel">
          <h2>
            {{ published ? "Расписание опубликовано" : "2. Проверка" }} · {{ year }} ·
            {{ term === ScheduleTerm.Autumn ? "Осень" : "Весна" }}
          </h2>
          <ScheduleSummary :report="report" :published="published">
            <template #details="{ index }"
              ><p v-if="!published">{{ fileDetails(index) }}</p></template
            >
          </ScheduleSummary>
          <Button v-if="published" icon="plus" :short-mode="false" @click="reset"
            >Новый импорт</Button
          >
          <Button v-else variant="ghost" icon="cancel" :short-mode="false" @click="discard"
            >Отменить импорт</Button
          >
        </section>
        <template v-if="!published">
          <form class="panel" @submit.prevent="recheck">
            <h2>3. Согласование</h2>
            <p class="text-sm text-second">
              Раскройте файл, чтобы сверить записи с оригиналом и выбрать значения из справочников.
              Оставьте аудиторию пустой для дистанционного занятия.
            </p>
            <ScheduleCorrections v-model="files" :directory="directory" />
            <details v-if="teachers.length" class="hairline rounded-input p-4">
              <summary class="cursor-pointer text-sm font-semibold">
                Привязки преподавателей ({{ teachers.length }})
              </summary>
              <p class="mt-3 text-sm text-second">
                Выберите аккаунт из предложенных совпадений или оставьте только подпись. Привязка
                действует для всех семестров.
              </p>
              <ScheduleTeacherSelect
                v-for="teacher in teachers"
                :key="teacher.name"
                :teacher="teacher"
                :accounts="directory.scheduleTeacherAccounts"
                @select="teacher.userId = $event"
              />
            </details>
            <p v-if="dirty" class="text-sm font-semibold">Изменения ещё не проверены</p>
            <Button type="submit" icon="refresh" variant="soft" :short-mode="false" :disabled="busy"
              >Пересчитать отчёт</Button
            >
          </form>
          <section class="panel">
            <h2>4. Публикация</h2>
            <p v-if="errors || dirty" class="text-sm">
              Исправьте ошибки и пересчитайте отчёт перед публикацией.
            </p>
            <template v-else>
              <label v-if="creates" class="approval"
                ><input v-model="approveCreation" type="checkbox" />Создать все новые объекты из
                отчёта</label
              >
              <label v-if="removes" class="approval"
                ><input v-model="approveRemoval" type="checkbox" />Удалить исчезнувшие занятия этих
                групп</label
              >
              <label v-if="conflicts" class="approval"
                ><input v-model="acceptConflicts" type="checkbox" />Пересечения проверены и
                допустимы</label
              >
            </template>
            <Button icon="save" :short-mode="false" :disabled="busy || blocked" @click="publish"
              >Опубликовать</Button
            >
          </section>
        </template>
      </template>
    </fieldset>
    <template v-else-if="tab === 1">
      <fieldset :disabled="busy" class="panel">
        <h2>Преподаватели · {{ directory.scheduleTeachers.length }}</h2>
        <p class="text-sm text-second">
          Выбор сохраняется сразу для всех занятий с этой подписью. Чтобы снять привязку, выберите
          «Без аккаунта».
        </p>
        <ScheduleTeacherSelect
          v-for="teacher in directory.scheduleTeachers"
          :key="teacher.id ?? teacher.name"
          :teacher="teacher"
          :accounts="directory.scheduleTeacherAccounts"
          @select="changeLink(teacher.id, $event)"
        />
      </fieldset>
      <section class="panel">
        <h2>Предметы · {{ directory.scheduleSubjects.length }}</h2>
        <p v-for="name in directory.scheduleSubjects" :key="name" class="break-words text-sm">
          {{ name }}
        </p>
      </section>
    </template>
    <template v-else>
      <p v-if="loadingHistory">Загрузка…</p>
      <p v-else-if="historyError">Не удалось загрузить историю</p>
      <p v-else-if="!history?.scheduleImportHistory.length">Нет завершённых импортов</p>
      <details v-for="batch in history?.scheduleImportHistory" :key="batch.id" class="panel">
        <summary class="cursor-pointer font-medium">
          № {{ batch.id }} · {{ batch.term === ScheduleTerm.Autumn ? "Осень" : "Весна" }}
          {{ batch.year }} · {{ batch.status === "PUBLISHED" ? "Опубликовано" : "Отменено" }}
        </summary>
        <p class="text-sm text-second">
          {{ new Date(batch.updatedAt).toLocaleString("ru-RU", { timeZone: "Europe/Moscow" }) }} МСК
          · Администратор {{ batch.adminId ?? "удалён" }}
        </p>
        <ScheduleSummary :report="batch.report" :published="batch.status === 'PUBLISHED'" />
      </details>
      <div class="flex gap-2">
        <Button
          v-if="offset"
          icon="arrow-right"
          variant="soft"
          :short-mode="false"
          @click="offset -= 20"
          >Новее</Button
        >
        <Button
          v-if="history?.scheduleImportHistory.length === 20"
          icon="arrow-right"
          variant="soft"
          :short-mode="false"
          @click="offset += 20"
          >Старее</Button
        >
      </div>
    </template>
  </AdminPage>
</template>
<style scoped>
@reference "../root.css";
.panel {
  @apply glass hairline min-w-0 space-y-4 rounded-card p-4 shadow-card sm:p-6;
}
h2 {
  @apply text-lg font-semibold;
}
.field {
  @apply hairline mt-1 block w-full rounded-input bg-bg p-3;
}
.approval {
  @apply flex items-center gap-3 text-sm;
}
.approval input {
  @apply h-5 w-5 shrink-0 accent-accent;
}
</style>
