# Private → Public behavioral parity manifest

Public keeps the same working capabilities as the private Day Dev skill while excluding identity, secrets, private memory,
real local configuration, customer/project data, production state and operational ledgers.

## Mapped names

| Private capability | Public counterpart | Reason |
|---|---|---|
| `personal_engineering_style_skill.md` | `engineering_work_style_skill.md` | Generic engineering behavior without an individual profile |
| `personal_design_style_skill.md` | `frontend_design_skill.md` | General design reasoning without private brand/preference history |
| `personal_web_build_style_skill.md` | `engineering_work_style_skill.md` + framework skills | General build patterns without project-specific tokens/statuses |

## Intentional exclusions

- `memory/` operational records, chat/story history, project knowledge, current work and deployment ledgers
- private `references/` containing real projects, people, hosts, IDs, inventories or internal artifacts
- machine-specific adapters/configuration and any credential, token, cookie, environment value or access-bearing URL

Every other top-level private `*_skill.md` must exist under the same public filename. Run
`python3 scripts/validate_public_parity.py` beside the private checkout to verify the live denominator.

## Script parity

- Reusable generic utilities are copied under the same filename, including handoff, corpus/compaction/contradiction audits,
  workspace/project inventories, document/OCR helpers, evaluation, usage analysis and export helpers.
- `validate_brain.sh` maps to the stricter public-safe `validate_public.sh`.
- Intentionally excluded scripts are represented by deterministic filename hashes in `scripts/validate_public_parity.py`
  so the public validator can detect drift without publishing private product names. They cover project-specific tests,
  organization/version-specific templates, private document examples, private traceability artifacts and local cleanup.
  Their reusable principles live in the public domain skills instead.
- The validator fails if a new private script has neither a direct public counterpart, an explicit mapping nor an explicit
  exclusion, preventing silent drift after future `update skill public` runs.
