<template>
  <div class="mx-auto max-w-3xl pb-12">
    <article class="prose prose-slate max-w-none space-y-6 rounded-2xl bg-surface-elevated p-8 shadow-sm ring-1 ring-edge">
      <header class="space-y-2 not-prose">
        <p class="text-xs font-semibold uppercase tracking-wide text-primary">REQ-LEGAL-01 · 02</p>
        <h1 class="text-3xl font-bold tracking-tight text-ink">用户协议</h1>
        <p class="text-sm text-ink-muted">生效日期：2026 年 5 月 26 日 · V1 草案（上线前建议经法务审阅）</p>
      </header>

      <section>
        <h2>1. 服务说明</h2>
        <p>
          「花卉百科」（下称「本网站」）提供花卉相关科普条目浏览、图鉴筛选、全文检索，以及注册用户的收藏、笔记与内容贡献等功能。
          使用本网站即表示您已阅读并同意本协议。
        </p>
      </section>

      <section>
        <h2>2. 帐号与使用规范</h2>
        <ul>
          <li>注册时须提供真实、有效的电子邮箱，并妥善保管登录凭证。</li>
          <li>不得利用本网站发布违法信息、垃圾内容，或干扰网站正常运行。</li>
          <li>用户贡献的内容须遵守来源与署名要求；管理员有权审核、拒绝或下线不符合规范的内容。</li>
        </ul>
      </section>

      <section>
        <h2>3. 内容免责（REQ-LEGAL-02）</h2>
        <p>
          本网站条目中的养护、观赏、毒性、物候与形态描述等信息<strong>仅作一般科普与参考</strong>，
          不构成植保处方、农药或兽药使用指导，亦不构成任何医疗健康或专业园艺建议。
          涉及人身、财产或环境安全的事项，请咨询具备资质的专业人士或当地主管部门。
        </p>
      </section>

      <section>
        <h2>4. 知识产权</h2>
        <p>
          条目正文、结构化数据与站内设计受适用法律保护。条目引用的外部来源与图片许可以条目页「来源」Tab 所示为准。
          未经授权，不得批量抓取或商业性再分发本网站内容（礼貌抓取与 robots 规则见站点 robots.txt）。
        </p>
      </section>

      <section>
        <h2>5. 服务变更与终止</h2>
        <p>
          我们可能因维护、升级或合规需要调整功能；对严重违反本协议的行为，有权限制或终止帐号。
          您可在「帐户与安全」申请注销；注销后的数据处理见
          <NuxtLink class="text-primary underline-offset-4 hover:underline" to="/legal/privacy">隐私政策</NuxtLink>。
        </p>
      </section>

      <section>
        <h2>6. 联系我们</h2>
        <p>如有疑问，请通过网站页脚提供的联系方式与我们沟通（运营邮箱以部署环境配置为准）。</p>
      </section>
    </article>
  </div>
</template>

<script setup lang="ts">
useSiteSeo({
  title: '用户协议',
  description: '花卉百科用户使用条款、内容免责与帐号规范（REQ-LEGAL-01～02）。',
})
</script>
