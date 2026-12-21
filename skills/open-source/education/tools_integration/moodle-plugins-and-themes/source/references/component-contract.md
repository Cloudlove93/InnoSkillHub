# Plugin types, Frankenstyle identity, and layout

Derive names from the registered plugin type, not the filesystem shape. The `moodle-{plugintype}_{pluginname}` convention here refers to Moodle software extension repos, never to this Agent Skill.

## Establish the development contract

Before editing:

1. Read repository instructions and inspect the component, existing tests, build configuration, and supported branches.
2. Identify the requested behavior, affected contexts, users, permissions, data, and failure modes.
3. Record the plugin type, short directory name, full component name, installation path, dependencies, and supported Moodle/PHP/database combinations.
4. Inspect installed Moodle source and version-matched official documentation before using unfamiliar APIs, callbacks, hooks, or frontend conventions. Verify signatures and deprecations; do not invent APIs.
5. Determine whether the checkout uses a `public/` webroot layout. Resolve paths from the actual checkout; do not blindly insert or remove `public/`.
6. Preserve existing component identity and public contracts during fixes. Do not rename a published component as a cosmetic refactor.
7. Ask only for missing decisions that affect behavior, data loss, compatibility, or authorization. Proceed with routine reversible implementation choices.

Use the smallest appropriate extension point. Prefer a specific plugin type over `local` when that type owns the required lifecycle. Keep core and third-party files untouched unless the task explicitly targets those components.

## Select the plugin type before naming anything

Use the following representative mappings. Treat paths as relative to the Moodle code/webroot that contains plugin directories. Confirm the complete registry with the target branch's plugin manager or `core_component`; not every type exists in every release.

| Purpose | Type | Example component | Example installation directory |
| --- | --- | --- | --- |
| Local integration or cross-cutting extension | `local` | `local_example` | `local/example/` |
| Site administration tool | `tool` | `tool_example` | `admin/tool/example/` |
| Course activity/resource | `mod` | `mod_example` | `mod/example/` |
| Block | `block` | `block_example` | `blocks/example/` |
| Site theme | `theme` | `theme_example` | `theme/example/` |
| Course format | `format` | `format_example` | `course/format/example/` |
| Authentication method | `auth` | `auth_example` | `auth/example/` |
| Enrolment method | `enrol` | `enrol_example` | `enrol/example/` |
| Text filter | `filter` | `filter_example` | `filter/example/` |
| Report | `report` | `report_example` | `report/example/` |
| Grade report | `gradereport` | `gradereport_example` | `grade/report/example/` |
| Grade import/export | `gradeimport` / `gradeexport` | `gradeexport_example` | `grade/export/example/` |
| Question type | `qtype` | `qtype_example` | `question/type/example/` |
| Question behaviour | `qbehaviour` | `qbehaviour_example` | `question/behaviour/example/` |
| Question import/export format | `qformat` | `qformat_example` | `question/format/example/` |
| Question bank extension | `qbank` | `qbank_example` | `question/bank/example/` |
| Repository | `repository` | `repository_example` | `repository/example/` |
| Portfolio | `portfolio` | `portfolio_example` | `portfolio/example/` |
| Availability condition | `availability` | `availability_example` | `availability/condition/example/` |
| Assignment submission subplugin | `assignsubmission` | `assignsubmission_example` | `mod/assign/submission/example/` |
| Assignment feedback subplugin | `assignfeedback` | `assignfeedback_example` | `mod/assign/feedback/example/` |

For editor, AI, communication, and other subplugins, inspect the owning component's registration and API. Derive the component from the registered subplugin type; never infer its prefix from its immediate folder alone. Declare parent dependencies when required.

### Apply naming rules and exceptions

- Choose a concise lowercase short name that satisfies the target type's validation rules. Prefer letters and avoid unnecessary punctuation, underscores, version numbers, or branding collisions.
- Set `$plugin->component` to the exact full Frankenstyle name, such as `tool_example`, even when the installation folder is only `example/`.
- Use the full component in namespaces, language lookups, configuration ownership, AMD module identifiers, and template identifiers.
- Use lowercase meaningful PHP variables such as `$courseid`, `$targetcategory`, and `$courses`. Avoid PHP variable names such as `$courseId` or `$course_id`; do not create new uppercase global variables.
- Name PHP methods with descriptive lowercase words separated by underscores, such as `create_job()`. Prefix global functions with the full component unless an established callback contract specifies otherwise.
- Prefer autoloaded namespaced classes. Put `local_example\task\process_job` in `classes/task/process_job.php`. Use `local` as a second namespace segment for further internal organization when appropriate; follow Moodle's namespace rules.
- Prefer class constants such as `STATUS_PENDING`; prefix global constants with the uppercase component.
- Prefix plugin-owned tables with the component, except established activity-module tables, which traditionally use the short module name. Respect XMLDB limits and database portability.
- Name capabilities using the registered type and short name, such as `local/example:manage`, `mod/example:view`, or `block/example:addinstance`; never derive `blocks/example` from the plural filesystem path.
- Keep standard language files at `lang/en/<component>.php`. Preserve the activity-module exception: `mod_example` uses `lang/en/example.php`.
- Preserve framework-required legacy entry classes/callbacks, such as `block_example` in `block_example.php`, `auth_plugin_example`, `enrol_example_plugin`, and `example_add_instance()` for an activity. Confirm their base classes, filenames, and signatures in the target API instead of forcing them into a generic namespace pattern.
- Apply JavaScript, CSS, Mustache, and PHP naming conventions separately. Do not impose PHP variable rules on every language.

### Name and structure the source repository

- For actual Moodle extension repositories, follow the established source-naming convention: `moodle-{plugintype}_{pluginname}`. Use the lowercase `moodle-` prefix, for example `moodle-local_clonecategory`, rather than `Moodle-local_clonecategory`.
- Treat this as a source-repository naming recommendation, not the plugin's runtime component name or installation directory. The historical Moodle checklist documents this convention; use the current Marketplace provider guidance for submission requirements.
- Derive the suffix from the full registered component, including subplugin types. Do not replace it with the display name, a plural filesystem directory, or a release number.

| Plugin type | Recommended repository name | Runtime component | Installation directory |
| --- | --- | --- | --- |
| Local plugin | `moodle-local_clonecategory` | `local_clonecategory` | `local/clonecategory/` |
| Administration tool | `moodle-tool_example` | `tool_example` | `admin/tool/example/` |
| Activity/resource | `moodle-mod_example` | `mod_example` | `mod/example/` |
| Block | `moodle-block_example` | `block_example` | `blocks/example/` |
| Theme | `moodle-theme_example` | `theme_example` | `theme/example/` |
| Course format | `moodle-format_example` | `format_example` | `course/format/example/` |
| Assignment submission subplugin | `moodle-assignsubmission_example` | `assignsubmission_example` | `mod/assign/submission/example/` |

- Place `version.php`, `classes/`, `lang/`, and other applicable plugin files directly at the repository root. Do not add a wrapping `local/clonecategory/` or `moodle-local_clonecategory/` directory inside that root.
- Clone into the required short installation directory explicitly. For example: `git clone https://github.com/OWNER/moodle-local_clonecategory.git local/clonecategory` from the appropriate Moodle code/webroot. Replace `OWNER` and verify the checkout layout before running it.
- Distinguish the repository root layout from release ZIP packaging: build the ZIP with the correct single short plugin directory, such as `clonecategory/`, containing `version.php`. Do not assume GitHub's automatically generated source archive has the correct installable wrapper name.
- Preserve an existing published repository unless renaming is requested or authorized. When renaming is in scope, update documented clone URLs, issue links, CI/release references, and Marketplace metadata as applicable; keep the runtime component and installation path unchanged.

## Organize by responsibility

Create only files required by behavior or the selected API. Do not manufacture an identical skeleton for every plugin type.

| Relative path | Responsibility |
| --- | --- |
| `version.php` | Component identity, build, release, minimum core version, maturity, dependencies |
| `classes/` | Autoloaded application logic and API implementations |
| `classes/form/` | Namespaced Moodle forms where supported |
| `classes/output/` | Renderables, exporters, and renderers where appropriate |
| `classes/task/` | Scheduled/ad hoc task implementations |
| `classes/privacy/provider.php` | Privacy API provider |
| `db/access.php` | Capability definitions |
| `db/install.xml` | Initial schema, authored through XMLDB tools |
| `db/upgrade.php` | Ordered existing-installation schema/data upgrades |
| `db/tasks.php` | Scheduled task registration, not ad hoc task instances |
| `db/events.php`, `db/services.php`, `db/hooks.php` | Observers, external services, or supported hooks when needed |
| `db/caches.php` | Cache definitions when needed |
| `lib.php` | Required integration callbacks; keep business logic elsewhere |
| `settings.php` | Administrative settings with suitable access controls |
| `lang/en/` | Required English strings; add other locales separately |
| `templates/` | Mustache templates |
| `amd/src/`, `amd/build/` | JavaScript source and generated distributable modules |
| `pix/`, `styles.css` | Plugin assets and narrowly scoped styles when appropriate |
| `tests/`, `tests/behat/` | PHP tests and acceptance scenarios |
| `cli/` | Explicit command-line entry points |

Keep browser entry points thin: bootstrap Moodle, validate input and authorization, call application logic, and render a response. Keep domain logic independently testable. Use dependency injection where it simplifies testing without introducing an unnecessary framework.

Use `__DIR__` or Moodle-provided absolute roots for filesystem includes, `moodle_url` for application URLs, and File API for managed user files. Never hardcode hostnames, database prefixes, server paths, or `moodledata` locations. Distinguish filesystem paths from public URLs.

## Upstream sources

Match these docs and the installed source to the target version; these links are not a support matrix.

- [Moodle plugin types (5.3 reference)](https://moodledev.io/docs/5.3/apis/plugintypes)
- [Common plugin files (5.3 reference)](https://moodledev.io/docs/5.3/apis/commonfiles)
- [Frankenstyle naming](https://moodledev.io/general/development/policies/codingstyle/frankenstyle)
- [Historical repository naming convention](https://moodledev.io/general/community/plugincontribution/checklist#code-repository-name)
