# Upstream changes

Every change that adds or edits a `.patch`, a bytecode adapter, or a `chromium_src` override (PLAN.md, Rule 3). Each one is extra rebase work.

| # | File | Mechanism | Reason |
|---|---|---|---|
| 1 | `chromium_src/components/regional_capabilities/regional_capabilities_utils.cc` (`GetDefaultEngine`) | Edit to Brave's existing `chromium_src` override | Default search engine is DuckDuckGo (regional variant). Human decision 2026-12-09. Tests: `chromium_src/components/search_engines/brave_template_url_prepopulate_data_unittest.cc`. |
