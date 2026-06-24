<script setup lang="ts">
const props = withDefaults(defineProps<{
  open: boolean
  title: string
  description: string
  confirmLabel?: string
  cancelLabel?: string
  variant?: 'danger' | 'default'
  busy?: boolean
}>(), {
  confirmLabel: '确定',
  cancelLabel: '取消',
  variant: 'default',
  busy: false,
})

const emit = defineEmits<{
  'update:open': [value: boolean]
  confirm: []
}>()

const titleId = `confirm-dialog-title-${useId()}`

function close() {
  if (props.busy)
    return
  emit('update:open', false)
}

function onConfirm() {
  if (props.busy)
    return
  emit('confirm')
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-[60] flex items-end justify-center bg-black/40 p-4 sm:items-center"
      role="presentation"
      @click.self="close"
    >
      <div
        class="w-full max-w-md rounded-2xl border border-edge bg-white p-6 shadow-lg"
        role="alertdialog"
        aria-modal="true"
        :aria-labelledby="titleId"
        aria-describedby="confirm-dialog-description"
      >
        <h2 :id="titleId" class="text-lg font-semibold text-ink">
          {{ title }}
        </h2>
        <p id="confirm-dialog-description" class="mt-3 text-sm leading-relaxed text-ink-muted">
          {{ description }}
        </p>
        <div class="mt-6 flex flex-wrap justify-end gap-3">
          <button
            type="button"
            class="ui-btn-secondary min-h-10"
            :disabled="busy"
            @click="close"
          >
            {{ cancelLabel }}
          </button>
          <button
            type="button"
            class="min-h-10 rounded-xl px-5 py-2 text-sm font-semibold disabled:opacity-60"
            :class="variant === 'danger'
              ? 'bg-danger text-white hover:opacity-90'
              : 'bg-primary text-[rgb(40_45_38)] hover:opacity-90'"
            :disabled="busy"
            @click="onConfirm"
          >
            {{ busy ? '处理中…' : confirmLabel }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>
