<template>
  <label class="inline-flex items-center gap-2 text-sm">
    <span class="sr-only">所在地区</span>
    <span class="hidden text-ink-muted sm:inline">地区</span>
    <select
      :value="province ?? ''"
      class="h-9 max-w-[7.5rem] rounded-lg border border-edge bg-white/90 px-2 text-sm text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary sm:max-w-[8.5rem]"
      @change="onChange"
    >
      <option value="">未设置</option>
      <option v-for="p in provinceOptions" :key="p" :value="p">
        {{ p }}
      </option>
    </select>
  </label>
</template>

<script setup lang="ts">
import type { ChinaProvince } from '~/constants/china-regions'

const { province, setProvince, provinceOptions } = useUserRegion()

function onChange(event: Event) {
  const value = (event.target as HTMLSelectElement).value
  setProvince(value ? (value as ChinaProvince) : null)
}
</script>
