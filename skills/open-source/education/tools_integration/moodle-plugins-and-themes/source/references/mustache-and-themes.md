# Mustache, JavaScript, and parent themes

Core, plugin, and parent-theme templates have distinct identities and cache behavior. Choose the smallest override and test it as part of the real rendering stack.

## Build frontend behavior and Mustache templates correctly

Apply this section to templates in any plugin, not only themes.

- Prepare context in PHP output classes/exporters or a defined frontend data layer. Keep permission checks, database queries, and business rules out of Mustache.
- Address templates as `component/template_name`; use partials and existing core UI components where appropriate.
- Use escaped `{{value}}` by default. Use triple braces only for intentionally trusted, correctly formatted HTML; document that context contract.
- Document template inputs, example JSON, and required behavior hooks. Keep repeated template instances free of duplicate IDs.
- Use `data-*` hooks for behavior and classes for styling. Keep the hook contract stable when overriding templates.
- Keep meaningful JavaScript in Moodle modules. Use the branch's supported ES-module/AMD build conventions, Moodle AJAX/external APIs, strings, notifications, and rendering APIs.
- Rebuild JavaScript with the repository's supported toolchain; do not hand-edit generated files or distribute stale `amd/build` assets.
- Use `get_string()` in PHP and supported language helpers in templates/JavaScript. Avoid concatenated translated fragments and hardcoded interface text.
- Test keyboard interaction, focus, accessible names, error messages, contrast, zoom, mobile layouts, long text, RTL, and reduced motion where relevant.
- Use valid semantic HTML. Avoid inline event attributes, unsafe HTML injection, global JavaScript state, and unexplained CSS specificity escalation.

## Apply theme-specific architecture

Treat a Moodle theme as the `theme` plugin type; do not confuse it with a reusable Mustache template or a course format.

- Use `theme_example` as the component, `theme/example/` as the directory, `lang/en/theme_example.php` for strings, and the short theme name in `$THEME->name`.
- Inspect the target branch's theme APIs and parent theme before creating `config.php`, layouts, settings, SCSS callbacks, or renderer overrides.
- Prefer supported inheritance over copying an entire parent theme. Declare the actual parent chain and dependencies; keep override scope minimal.
- Keep layout PHP in `layout/`, reusable markup in `templates/`, and SCSS in `scss/` as appropriate to the parent/build model. Add only required renderers and callbacks.
- Override a component template under `theme/example/templates/<original_component>/<original_template>.mustache`; preserve nested paths and required context/behavior hooks. Recheck upstream changes during upgrades.
- Retain required output regions, head/footer output, navigation, blocks, accessibility landmarks, and JavaScript initialization expected by Moodle layouts.
- Match the target branch's Bootstrap, icon, and frontend conventions; do not assume one Bootstrap version across all supported Moodle versions.
- Reuse design tokens and parent SCSS entry points. Keep custom styles scoped, support RTL through logical properties where appropriate, and verify supported color modes.
- Validate theme settings and uploaded branding through Moodle APIs. Route theme files through appropriate theme file-serving mechanisms and invalidate generated assets when settings change.
- Avoid external fonts, trackers, and CDNs by default; assess licensing, performance, privacy, offline behavior, and explicit project requirements before adding them.
- Test representative login, dashboard, course, activity, form, administration, error, and modal views under multiple roles. Check cache-enabled production behavior as well as designer mode.
- Keep business functionality and persistent domain data in a suitable functional plugin when possible; do not make it depend on the active theme.

## Upstream sources

Match these docs and the installed source to the target version; these links are not a support matrix.

- [Theme plugins (5.3 reference)](https://moodledev.io/docs/5.3/apis/plugintypes/theme)
- [Mustache and overrides (5.3 reference)](https://moodledev.io/docs/5.3/guides/templates)
