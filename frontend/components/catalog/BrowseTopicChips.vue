<template>
  <section aria-labelledby="browse-topic-heading">
    <h2 id="browse-topic-heading" class="catalog-section-label">
      专题
    </h2>
    <div class="mt-3 flex flex-wrap gap-2">
      <NuxtLink
        :to="buildBrowseLocation({ page: 1, topic: undefined })"
        replace
        :class="!topic ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
      >
        全部
      </NuxtLink>
      <NuxtLink
        v-for="chip in BROWSE_TOPIC_CHIPS"
        :key="chip.slug"
        :to="buildBrowseLocation({ page: 1, topic: chip.slug })"
        replace
        :class="topic === chip.slug ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
      >
        {{ chip.name_zh }}
      </NuxtLink>
    </div>
  </section>
</template>

<script setup lang="ts">
import { BROWSE_TOPIC_CHIPS } from '~/constants/browse-api'

const { topic, buildBrowseLocation } = useBrowseQuery()
</script>
