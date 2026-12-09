# Contributing

## Issues first

If something feels off, or you have an idea, open an issue at [github.com/kjblythe/workflow-coach/issues](https://github.com/kjblythe/workflow-coach/issues). You need a free GitHub account. Issues are public, so leave out anything private.

The easiest way to write one is to let the plugin draft it. Add `feedback` after the command you were using, such as `/workflow-coach:guide feedback`. Claude asks two short rounds of questions and writes a note about how the skill behaved. It leaves out your work: no file names, paths, links, names of people or companies, and none of your answers to the skill's own questions. You see the whole note first, and you choose whether to save it. Claude never sends it; you paste it into the issue yourself.

## Then pull requests

Agree the change in an issue before you open a pull request, so neither of us spends time on something that won't land.

- The plugin itself is in `plugin/`. That's the only folder people install.
- The README's images and the live samples are in `docs/`, which GitHub Pages serves.
- Before you open the pull request, run `python3 tools/check.py` (it needs Node 22 or later too). It checks that installs still copy only `plugin/`, that every link and image on the README and this page resolves, and that the samples load nothing from outside their own site.

By contributing, you agree that your work is under the [MIT License](LICENSE).
