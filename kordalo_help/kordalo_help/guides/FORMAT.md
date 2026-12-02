# Guide format (shared contract between the guides and the assistant)

One Markdown file per topic at `guides/<area>/<NN>-<slug>.md`, e.g. `guides/trader-desk/02-quick-sale.md`.
Areas: `getting-started`, `trader-desk`, `selling`, `point-of-sale`, `buying`, `stock`, `accounting`,
`companies-and-users`.

Front matter (YAML, required):

```
---
title: Quick Sale                    # shown in the Help page and cited by the assistant
summary: One sentence on what this guide answers.
app: trader_desk                     # kordalo | trader_desk  (hidden when that app is not installed)
roles_any: [Accounts User, Sales User]   # optional; guide shown if the user has any of these (System Manager sees all)
keywords: [sell, sale, walk-in, discount, sell by amount]   # optional extra search words, incl. Urdu/Roman Urdu terms
---
```

Body: `# Title`, a `**Where:**` line naming the exact menu path / page, then `## ` sections. Each `## `
section must make sense on its own (the assistant retrieves sections, not whole files). Short sentences,
numbered steps, exact button and field labels as they appear in Kordalo, no screenshots.
