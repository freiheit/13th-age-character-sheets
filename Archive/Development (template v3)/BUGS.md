# Known bugs

Bugs that aren't fixed yet, in template v3 with script v8. When one is fixed, it moves to `CHANGELOG.md` under the release that fixes it.

`node simulator/reproduce-bugs.js` shows all three without Google.

## A power you can't afford still gets used

- **What happens:** with 0 Ki, ticking a power whose usage is `1/arc + 1 Ki` says you're short, but the box stays ticked and the power's bonus switches on. Unticking it then gives you 1 Ki you never spent.
- **Should happen:** the tick is refused and nothing changes.
- **Until it's fixed:** untick the power, then set the counter back by hand.

## Undoing a power doesn't always give its cost back

- **What happens:** if a counter has no number under Full on the Character tab, unticking a power that spent from it leaves the counter as it was. The message still says the points are back.
- **Should happen:** the cost goes back to the counter.
- **Until it's fixed:** fill in Full for every counter, or correct the counter by hand.

## A bonus with a blank Lasts gives a broken message

- **What happens:** using a power switches on its bonus as it should, but the message ends in "until the .".
- **Should happen:** the message leaves that part out, or says how long the bonus lasts.
- **Until it's fixed:** pick something under Lasts for every bonus.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
