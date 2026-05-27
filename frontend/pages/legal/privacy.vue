<template>
  <div class="mx-auto max-w-3xl pb-12">
    <article class="prose prose-slate max-w-none space-y-6 rounded-2xl bg-surface-elevated p-8 shadow-sm ring-1 ring-edge">
      <header class="space-y-2 not-prose">
        <p class="text-xs font-semibold uppercase tracking-wide text-primary">REQ-LEGAL-01 · 03</p>
        <h1 class="text-3xl font-bold tracking-tight text-ink">隐私政策</h1>
        <p class="text-sm text-ink-muted">生效日期：2026 年 5 月 26 日 · V1 草案（上线前建议经法务审阅）</p>
      </header>

      <section>
        <h2>1. 我们收集的信息</h2>
        <p>为提供登录、个性化与内容审核服务，我们可能处理以下数据：</p>
        <ul>
          <li><strong>帐号信息</strong>：电子邮箱、显示名称（可选）、密码哈希（不存储明文密码）。</li>
          <li><strong>UGC 数据</strong>：收藏、私有笔记、待审/已审贡献内容及其时间戳。</li>
          <li><strong>技术日志</strong>：访问时间、请求路径、响应状态、客户端 IP 与 User-Agent（用于安全与故障排查）。</li>
        </ul>
      </section>

      <section>
        <h2>2. Cookie 与会话（REQ-LEGAL-03）</h2>
        <p>
          登录成功后，服务端通过名为 <code>session</code> 的 HttpOnly Cookie 维持会话，用于识别已登录用户并保护写操作。
          该 Cookie 不含明文密码；您退出登录或会话过期后将失效。
        </p>
      </section>

      <section>
        <h2>3. 信息使用目的</h2>
        <ul>
          <li>提供注册、登录、邮箱验证与密码重置；</li>
          <li>保存收藏与笔记，展示贡献审核状态；</li>
          <li>检测滥用、限流与审计管理员操作；</li>
          <li>在法律法规要求范围内配合监管或司法请求。</li>
        </ul>
      </section>

      <section>
        <h2>4. 保留期限</h2>
        <ul>
          <li><strong>访问日志</strong>：默认保留 <strong>90 天</strong>，到期自动删除或匿名化（可在运维配置中调整）。</li>
          <li><strong>帐号与 UGC</strong>：在您使用服务期间持续保存；注销后按第 5 节处理。</li>
        </ul>
      </section>

      <section>
        <h2>5. 帐号注销与删除（FR-USER-08）</h2>
        <p>您申请注销后，我们将：</p>
        <ul>
          <li>删除或匿名化<strong>收藏、私有笔记、待审草稿</strong>及可识别个人身份的信息；</li>
          <li>对已合并入条目版本历史的贡献，保留匿名化后的内容修订记录，或按审核策略移除可识别信息（以管理员审计日志为准）；</li>
          <li>在法律要求的留存期内，可能保留必要的安全与合规日志。</li>
        </ul>
      </section>

      <section>
        <h2>6. 共享与跨境</h2>
        <p>
          我们不会出售您的个人信息。除法律要求、基础设施托管（如云数据库/对象存储）或经您同意外，不向第三方披露可识别信息。
          若未来涉及跨境传输，将按届时适用法律更新本政策。
        </p>
      </section>

      <section>
        <h2>7. 您的权利</h2>
        <p>您可访问、更正帐户资料，或通过注销流程删除个人数据。如有隐私相关疑问，请通过页脚联系方式与我们联系。</p>
      </section>

      <section>
        <h2>8. 政策更新</h2>
        <p>
          我们可能更新本政策并在本页标注生效日期。重大变更时，将通过站内通知或注册邮箱提示。
          继续使用服务即视为接受更新后的政策。
        </p>
      </section>
    </article>
  </div>
</template>

<script setup lang="ts">
useSiteSeo({
  title: '隐私政策',
  description: '花卉百科个人信息、Cookie 会话、日志保留与帐号注销说明（REQ-LEGAL-03）。',
})
</script>
