# To do

Improvements that aren't bugs. Bugs are in `BUGS.md`.

## Battle repeats three color rules 31 times each

- **Now:** the conditional formats on Battle have the same three rules, 31 times over. Every copy covers other cells but does the same thing.
- **Why it matters:** a change to one color or condition has to be made 31 times, and a missed copy is hard to spot. It doesn't give wrong results today.
- **Better:** three rules that each cover all the ranges. One conditional format can list several ranges, and Google shifts the formula for each cell.
- **Watch out:** the first matching rule wins, so keep the order. Compare screenshots of a character in the middle of a fight before and after.

---

The sheet design, formulas, scripts and these notes are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 13th Age content belongs to Pelgrane Press. This is an unofficial fan project, not affiliated with or endorsed by Pelgrane Press.
