# Worked scenarios

These examples show how to select the right reference and verify a result. No example is a report of tests actually executed.

## Add user-linked settings to an existing local plugin

**Prompt:** “Add course-scoped saved preferences to `local_example` and keep old installs working.”

**Route:** [Component contract](../references/component-contract.md), [PHP and lifecycle](../references/php-and-lifecycle.md), [access and privacy](../references/access-and-privacy.md), and the applicable [testing checks](../references/testing-and-release.md).

1. Resolve the target checkout's code root before using `local/example/`. Keep the Frankenstyle component, existing install path and names intact.
2. Select schema changes and upgrade/savepoint handling for an existing install. Enforce the course context and relationships at the operation. Treat user-linked preferences as personal data even if a core subsystem stores them.
3. Test fresh install and upgrade, authorized access for the right context, denied access elsewhere, and user-specific export/erasure. In a release ZIP, confirm that `example/version.php` is under the single short-name wrapper.

## Override just the course card in a child theme

**Prompt:** “Change how a course card looks on mobile and in Arabic; don't fork the parent.”

**Route:** [Mustache and themes](../references/mustache-and-themes.md). Locate the original template and use the component name in the theme's override path. Preserve context keys and behavior hooks. Test warm-cache output, keyboard/focus, and long RTL strings; do not move course data logic into Mustache.
