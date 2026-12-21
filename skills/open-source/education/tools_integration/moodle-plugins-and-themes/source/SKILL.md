---
name: moodle-plugins-and-themes
description: "Develop, review, and package Moodle LMS plugins and themes. Use for plugin types and Frankenstyle names, version.php and XMLDB upgrades, contexts and capabilities, the Privacy API, tasks, Mustache, AMD, and parent themes."
license: MIT
---

# Moodle Plugins and Themes

Use this skill for a Moodle LMS plugin, theme, or component template change. Do not apply Moodle's naming or Privacy API to unrelated PHP projects or use this workflow merely to configure an LMS.

## Start with the component identity

- Resolve the target branch, PHP/database range, code root (including `public/` only when present), and the smallest registered plugin type that owns the behavior. Inspect the plugin manager and a same-branch example before choosing entry points and callbacks.
- Record each identity separately: source-repo name, full Frankenstyle component, installation path, and ZIP wrapper. For example, `moodle-local_example` (source convention), `local_example` (component), `local/example/` relative to the code root, and `example/` at the ZIP root. Preserve a published component and check legacy exceptions: `mod_example` uses `lang/en/example.php`.
- Decide the affected contexts, capabilities, and data ownership. Preserve core/parent code and other components unless they are the explicit target. In a review, report findings without editing unless asked.

## Choose what to read

- [Plugin types, Frankenstyle identity, and layout](references/component-contract.md) — Read before choosing a type, slug, path, namespace, or package layout.
- [PHP, XMLDB upgrades, and plugin lifecycle](references/php-and-lifecycle.md) — Read for version bumps, schema changes, type-specific callbacks, and removal.
- [Context authorization, Privacy API, and tasks](references/access-and-privacy.md) — Read for browser/CLI/external entry points, personal data, or background work.
- [Mustache, JavaScript, and parent themes](references/mustache-and-themes.md) — Read for templates, supported AMD builds, theme inheritance, and RTL.
- [PHPUnit, Behat, and release packaging](references/testing-and-release.md) — Read for isolated testing and installable plugin ZIPs.

## Implement the affected lifecycle

1. **Code and schema:** Use the registered component and supported autoload/callback layout; do not invent a generic skeleton for subplugins. Align `version.php`, XMLDB base schema, branch/type-specific upgrade savepoints, and previous-release upgrade steps. Editing `install.xml` alone does not upgrade an existing site.
2. **Access and privacy:** Require login as applicable and enforce capabilities in the actual context, including file-serving callbacks. Verify object-context relationships; require POST and sesskey for state-changing browser actions, using the actual external API auth rules for services. Audit indirect storage, preferences, task payloads and external transfers before choosing a privacy provider; a plugin with no tables does not necessarily qualify for `null_provider`.
3. **UI and tasks:** Prepare context in PHP and render `component/template_name` with Mustache and branch-supported JS build conventions. Override the smallest parent/theme template while preserving hooks; do not hand-edit generated bundles. Use scoped, retryable tasks with minimal data and revalidation at execution time when needed.

## Verify in an isolated Moodle instance

Use Moodle's test bootstrap/data generators and PHPUnit; use Behat for role/UI or JavaScript journeys that need it. Test new install and upgrade on the selected matrix when release scope warrants them, plus relevant privacy/data cleanup, cache-enabled rendering, and RTL. Inspect the built plugin ZIP, not GitHub's default source wrapper. Record actual checks and untested combinations. See [worked scenarios](examples/worked-scenarios.md).

Use the user's language for the report unless they request another.
