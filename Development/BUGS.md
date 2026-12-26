# Known bugs

Bugs that aren't fixed yet, in template v4 with script v9.3. When one is fixed, it moves to `CHANGELOG.md` under the release that fixes it.

## A bonus with a blank Lasts gives a broken message

- **What happens:** using a power switches on its bonus as it should, but the message ends in "until the .".
- **Should happen:** the message leaves that part out, or says how long the bonus lasts.
- **Until it's fixed:** pick something under Lasts for every bonus.
- **Test:** "a bonus with no Lasts gets a whole message" in `simulator/test.js`. It is marked `todo`, so it doesn't count as a failure. Remove that mark when you fix the bug.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
