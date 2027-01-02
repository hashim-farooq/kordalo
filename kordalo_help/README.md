# Kordalo Help

An in-app Help page for Kordalo (`/app/help`): step-by-step user guides grouped by area, a guide
search, and an "Ask the assistant" chat that answers questions from the guides and, as the person asking,
from their own business.

## Guides

Markdown files in `kordalo_help/guides/<area>/<NN>-<slug>.md`; see `kordalo_help/guides/FORMAT.md`.
A guide is shown only when its `app` is installed on the site and the user has one of its
`roles_any` (System Manager sees every guide). Deep links: `/app/help/<area>/<slug>` or
`/app/help?guide=<area>/<slug>`.

Claude gets every guide with each question, except those marked `on_request: true`: of these it gets
the title and summary, and opens the ones it needs (the `read_guide` tool). So guides for less common
tasks add very little to the cost of a question.

## Assistant configuration

Each setting is read from the site config (`bench --site <site> set-config <key> <value>`) first and
then from the environment variable of the same name in upper case.

| Site config key        | Environment variable   | Default                                    |
| ---------------------- | ---------------------- | ------------------------------------------ |
| `help_ai_enabled`      | `HELP_AI_ENABLED`      | `1`                                        |
| `help_ai_providers`    | `HELP_AI_PROVIDERS`    | `anthropic,groq,openrouter` (tried in order; Claude always first when its key is set) |
| `help_ai_daily_limit`  | `HELP_AI_DAILY_LIMIT`  | `50` questions per user per day            |
| `help_ai_cache_ttl`    | `HELP_AI_CACHE_TTL`    | `86400` seconds                            |
| `anthropic_api_key`    | `ANTHROPIC_API_KEY`    | (none: provider skipped)                   |
| `anthropic_model`      | `ANTHROPIC_MODEL`      | `claude-opus-5-5` (effort `low`, server-side refusal fallback) |
| `groq_api_key`         | `GROQ_API_KEY`         | (none: provider skipped)                   |
| `groq_model`           | `GROQ_MODEL`           | `llama-3.3-70b-versatile`                  |
| `openrouter_api_key`   | `OPENROUTER_API_KEY`   | (none: provider skipped)                   |
| `openrouter_model`     | `OPENROUTER_MODEL`     | `meta-llama/llama-3.3-70b-instruct:free`   |
| `help_ai_lookups`      | `HELP_AI_LOOKUPS`      | `1` (Claude may look up the asker's own business: balances, sales, purchases, profit, cash and bank, stock, documents and their own access, as far as their role can see; `0` turns it off) |

Without any API key the guides and search still work and the chat says the assistant is unavailable.
Claude's answers show in the chat while they are written: the server sends the text so far to the
asker's own browser tab over Frappe's realtime connection (Socket.IO, event `kordalo_help_answer`).
Where that connection is down, the answer simply arrives whole.
Sent to the provider: the question, the recent chat, the screen name, a message Kordalo just showed
(when the person includes it), the asker's role names and the guides (Claude can read them all; the
other providers get matching excerpts). With `help_ai_lookups` on, Claude (and only Claude) also gets
the results of the lookups it makes in the asker's data (`lookups.py`), run with the asker's
permissions: customer, supplier, item, account, warehouse and company names, balances, totals of
sales, purchases, profit and expenses, cash and bank balances, stock, and the number, status, date
and amounts of documents. Lookups only read. Never the user's name or email.
