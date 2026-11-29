# Install, update, remove

## Install

In Claude Code, run these two commands:

```
/plugin marketplace add kjblythe/workflow-coach
/plugin install workflow-coach@workflow-coach
```

The first adds this repository as a plugin marketplace. The second installs the plugin from it. From a terminal, the same steps are:

```
claude plugin marketplace add kjblythe/workflow-coach
claude plugin install workflow-coach@workflow-coach
```

Then open a folder of your files in Claude Code and run `/workflow-coach:guide`.

## What lands on your computer

- **The plugin**, in `~/.claude/plugins/cache/workflow-coach/`. It's only the `plugin/` folder of this repository, about 1 MB: four skills, one hook, a shared rules folder and the deck template.
- **A copy of this repository**, in `~/.claude/plugins/marketplaces/workflow-coach/`. Claude Code keeps it to read the marketplace and check for updates.

By Claude Code's own estimate (`claude plugin details workflow-coach@workflow-coach`), the plugin adds about 850 tokens to every session. The rest loads only when a command runs.

## Update

```
/plugin marketplace update workflow-coach
/plugin update workflow-coach@workflow-coach
```

Restart Claude Code for the update to take effect. The plugin doesn't check for new versions by itself.

## Remove

```
/plugin uninstall workflow-coach@workflow-coach
/plugin marketplace remove workflow-coach
```

The first turns the plugin off and removes it. The second removes the marketplace. Files the plugin wrote in your folders, such as `CLAUDE.md` and plan files, stay where they are; delete them yourself if you don't want them.
