# PHP, XMLDB upgrades, and plugin lifecycle

Read the exact type’s entry points before creating files. Compare fresh install with upgrade from a published version and test both when schema or version handling changes.

## Manage versions and upgrades deliberately

- Maintain a monotonically increasing `$plugin->version` in Moodle's `YYYYMMDDXX` style; do not lower it or reuse an already distributed build for changed code.
- Use `$plugin->release` for a readable release label, for example `1.4.2`; keep release labels, tags, notes, and archives consistent.
- Set `$plugin->requires` using the actual Moodle build required by used APIs. Add dependency build numbers and supported/incompatible metadata only using the target version's documented semantics.
- Declare maturity honestly. Do not mark unverified software stable to satisfy a checklist.
- Keep fresh-install schema and upgrade steps consistent. Use version-guarded steps, XMLDB APIs, and the correct plugin-type upgrade savepoint. Editing `install.xml` alone does not update existing sites.
- Make upgrades recoverable and review long-running data migrations separately. Never assume DDL can be rolled back identically across databases.
- Verify clean install and upgrade from a supported previous release. Handle cache invalidation, default settings, retained data, and uninstall behavior intentionally.
- Separate declared support, tested combinations, successful CI runs, and untested expectations. Configure a compatibility matrix without claiming that configuration is a passed test.

## Write maintainable, portable PHP

- Follow Moodle Coding Style: four-space indentation, braces, consistent whitespace, and `else if`. Avoid closing PHP tags in PHP-only files.
- Add parameter, return, and property types where supported by the minimum PHP version and compatible with inherited signatures. Avoid syntax or libraries unavailable on supported branches.
- Use PHPDoc for contracts, non-obvious shapes, and side effects. Add component, copyright, and GPL-compatible license metadata as applicable. Explain decisions rather than narrating obvious statements.
- Use Moodle DML/DDL, Forms, Access, Output, Events, Cache, Task, Lock, and File APIs instead of duplicating core behavior.
- Use bound SQL parameters and Moodle placeholders such as `{local_example_jobs}`. Use database portability helpers for SQL differences. Avoid vendor-specific SQL unless explicitly required and isolated.
- Avoid N+1 queries, unbounded record loads, and repeated expensive scans. Use pagination, recordsets, and deliberate cache invalidation where appropriate.
- Keep transactions short and focused on database consistency; do not span expensive backup/restore operations or external calls without an API-supported reason.
- Catch exceptions only when adding useful context, performing safe cleanup, or implementing an explicit recovery policy. Never silently swallow failure or report partial work as complete.

## Apply type-specific lifecycle requirements

| Type or behavior | Additional considerations |
| --- | --- |
| Activity/resource | Verify lifecycle callbacks, module context, course-module integration, capabilities, completion, grading, backup/restore, and deletion according to supported features. |
| Block | Preserve required entry class, instance configuration, applicable page formats, context permissions, and multiple-instance behavior. |
| Authentication/enrolment | Preserve API signatures; test identity/enrolment lifecycle, role assignments, suspension, revocation, and credential handling. |
| Course format | Use the branch's course-format and reactive UI APIs; test sections, navigation, editing, and backup/restore where relevant. |
| Filter | Escape safely, avoid altering unsupported content, and account for execution frequency, trust, and cache effects. |
| Reports/admin tools | Enforce contextual access, bound queries/exports, and prevent unauthorized disclosure. |
| Question plugins | Respect question engine state, attempts, grading, serialization, and applicable import/export/backup contracts. |
| Data-owning plugin | Implement applicable deletion, backup/restore, privacy, events, and migration responsibilities; document intentional exclusions. |
| External integration | Define timeouts, retries, credential storage, least-privilege scopes, data transfers, and safe failure behavior. |

Do not implement every optional API merely to appear complete. Implement the APIs required by actual behavior and supported feature declarations.

## Upstream sources

Match these docs and the installed source to the target version; these links are not a support matrix.

- [Version metadata (5.3 reference)](https://moodledev.io/docs/5.3/apis/commonfiles/version.php)
- [Moodle coding style](https://moodledev.io/general/development/policies/codingstyle)
- [Select the target plugin type](https://moodledev.io/docs/5.3/apis/plugintypes)
