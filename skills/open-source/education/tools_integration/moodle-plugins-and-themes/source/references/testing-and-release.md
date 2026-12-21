# PHPUnit, Behat, and release packaging

Use the distribution rules for the channel you intend to use. The historical Plugins Directory checklist is useful for naming conventions, not a workflow for new Moodle Marketplace submissions.

## Validate meaningful behavior

Select checks proportional to the change. Use isolated test environments; do not initialize automated test databases against production data.

1. Run PHP lint and Moodle coding/documentation checks with the repository's tooling.
2. Use PHPUnit for meaningful logic and integration coverage; select Moodle test base classes and data generators appropriate to the subsystem. Match supported PHPUnit conventions.
3. Use Behat for important user journeys, role boundaries, and JavaScript behavior. Add regression tests for substantial defects, especially security, data integrity, and recovery failures.
4. Test privacy providers, upgrade paths, and backup/restore when affected.
5. Test background jobs for retries, partial failure, and duplicate execution when those risks exist.
6. Run relevant JavaScript lint/build checks and frontend tests. Visually inspect theme/template changes at desktop/mobile sizes and in RTL where supported.
7. Exercise supported Moodle/PHP/database combinations in CI. Test installation and upgrade packages, not only an already configured development site.

Do not write tests that merely restate implementation, inflate assertion counts, or claim success when checks were skipped. Report commands/environments actually used, results, and untested limitations. A workflow file is not evidence of a successful CI run.

## Package and report honestly

- Include the correct single plugin root directory in the distributable archive; verify it against the selected plugin type's installer expectations.
- Include required source and generated assets, compatible licenses, installation instructions, requirements, release notes, and known limitations.
- Exclude credentials, site configuration, local datasets, database dumps, caches, temporary outputs, and unnecessary development dependencies.
- Keep release metadata aligned with the committed source. For a new Moodle Marketplace listing, use the current submission guidelines rather than the legacy Plugins Directory workflow. Respect third-party asset licenses and attribution.
- Document cron, external service, parent-theme, and optional dependency requirements.
- Report the concrete change, relevant validation, remaining limitations, and any manual migration/deployment step.
- Do not claim Marketplace approval, badges, universal compatibility, security certification, legal compliance, or performance gains without corresponding evidence.

## Scoped completion checklist

Use only the rows relevant to the scoped change. When reporting results, name the host/application version, PHP/runtime, installation or upgrade source, exact check, result, and any untested variant. For preparations, keep the proposed archive and metadata reviewable; an external publish or a production deploy is a separate action.

- [ ] Correct plugin type, component identity, paths, namespaces, and legacy exceptions.
- [ ] Recommended repository name and root layout; repository, component, installation, and ZIP names distinguished.
- [ ] Version metadata and existing-installation upgrades consistent.
- [ ] Authorization, input validation, output safety, and personal-data handling verified.
- [ ] Applicable plugin lifecycle and failure/recovery paths covered.
- [ ] Theme/template behavior, translation, accessibility, and assets checked when affected.
- [ ] Relevant checks passed; unsupported or untested combinations identified.
- [ ] Distributable contents and documentation match implemented behavior.

## Upstream sources

Match these docs and the installed source to the target version; these links are not a support matrix.

- [Moodle PHPUnit workflow](https://moodledev.io/general/development/tools/phpunit)
- [Moodle Behat workflow](https://moodledev.io/general/development/tools/behat)
- [Moodle Marketplace submission guidelines](https://moodle.atlassian.net/wiki/external/ODRhYjAyNTY4NDVmNGJlNjljN2ViMzkwYzdmYmIwMGI)
- [Moodle developer source repository guidance and Marketplace migration notice](https://moodledev.io/general/community/plugincontribution)
