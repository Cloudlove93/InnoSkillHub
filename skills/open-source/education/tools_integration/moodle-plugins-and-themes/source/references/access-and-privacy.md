# Context authorization, Privacy API, and tasks

Start with which user can perform which operation in which context. A user preference or subsystem storage counts even if your package has no user table.

## Enforce security at every entry point

- Bootstrap browser entry points with the correct `config.php`; guard internal include files with `defined('MOODLE_INTERNAL') || die();` where appropriate. Mark CLI entry points with `CLI_SCRIPT` before bootstrap.
- Require login when applicable and validate capabilities in the correct system, category, course, module, or user context. An administrator-only menu is not endpoint authorization.
- Treat object IDs as untrusted: verify ownership, context relationships, and permitted source/destination access. Revalidate security assumptions when queued work executes.
- Validate inputs with Moodle parameter/form APIs; parameter cleaning does not replace authorization or business validation.
- Require POST and sesskey checks for state-changing browser actions. Use the appropriate authentication/context rules for external APIs rather than blindly applying browser checks.
- Escape output at the rendering boundary. Use Moodle formatting for rich content, and escape URLs, attributes, plain text, JSON, and JavaScript according to their actual contexts.
- Check uploaded file types, limits, and ownership. Enforce File API access in file-serving callbacks; avoid arbitrary filesystem access and path traversal.
- Do not expose secrets, tokens, SQL internals, personal payloads, or raw exception traces in user-facing output. Protect remote requests against unintended internal access and credential leakage.

## Implement privacy based on actual data flows

Inventory plugin tables, user IDs, logs, preferences, files, task payloads, caches, subsystem data, and external transfers. Treat user-linked operational records as potentially personal data.

- Implement `classes/privacy/provider.php` with interfaces appropriate to the data actually stored, linked, or exported.
- Describe personal-data metadata and external destinations. Implement context/user discovery, export, and deletion responsibilities as required by the selected Privacy API interfaces.
- Use `null_provider` only after confirming that no relevant personal data is stored, transferred, or caused to be stored through other subsystems. Do not select it merely because the plugin has no tables.
- Minimize collected data, retention time, and task payloads. Define safe handling of running jobs during deletion and avoid orphaned personal data.
- Test multiple users, contexts, export, deletion, and retention boundaries. Distinguish a working Privacy API implementation from legal certification or a guarantee of GDPR compliance.

## Design reliable background work

Use background tasks when work is unsuitable for a web request. Use the following safeguards in proportion to the operation:

- Store minimal serializable task data; reload and validate current records at execution time.
- Define explicit job states and safe work-unit boundaries. Record successful work durably and make retries idempotent where possible.
- Use Moodle Lock API for actual contention risks; document lock scope and release locks reliably. Do not claim locks prevent edits by unrelated components.
- Distinguish retries, cancellation, pause/resume, timeout, partial failure, and cleanup. Do not advertise these controls unless implemented and tested.
- Bound resource use; retain actionable logs without sensitive data. Document cron and worker requirements.
- Treat rollback as a separate destructive operation with permissions, ownership checks, and protection against deleting subsequently edited resources.
- Do not describe background processing as parallel execution or reduced lock time as improved total runtime without measurements.

## Upstream sources

Match these docs and the installed source to the target version; these links are not a support matrix.

- [Moodle security policies](https://moodledev.io/general/development/policies/security)
- [Privacy API (5.3 reference; switch to target branch)](https://moodledev.io/docs/5.3/apis/subsystems/privacy)
