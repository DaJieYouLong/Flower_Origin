import MarkdownIt from 'markdown-it'

let renderer: MarkdownIt | null = null

function getRenderer(): MarkdownIt {
  if (renderer)
    return renderer

  const md = new MarkdownIt({
    html: false,
    linkify: true,
    typographer: false,
  })

  const defaultLinkOpen = md.renderer.rules.link_open
    ?? ((tokens, idx, options, _env, self) => self.renderToken(tokens, idx, options))

  md.renderer.rules.link_open = (tokens, idx, options, env, self) => {
    const token = tokens[idx]
    if (token.attrIndex('target') < 0)
      token.attrPush(['target', '_blank'])
    else
      token.attrs![token.attrIndex('target')][1] = '_blank'
    token.attrPush(['rel', 'noopener noreferrer'])
    return defaultLinkOpen(tokens, idx, options, env, self)
  }

  renderer = md
  return renderer
}

/** 将 Markdown 转为已消毒 HTML（禁用原始 HTML，外链加 noopener）。 */
export function renderMarkdown(source: string): string {
  const trimmed = source.trim()
  if (!trimmed)
    return ''
  return getRenderer().render(trimmed)
}
