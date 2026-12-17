# dicey
Type `3d6+2`, press Enter, and dicey rolls the dice, shows every individual die, adds the modifier and logs the result in a scrolling history.

## The notation

dicey understands the shorthand used by tabletop role-playing games.

| Write | Meaning |
|---|---|
| `d20` | one twenty-sided die |
| `3d6` | three six-sided dice, summed |
| `3d6+2` | three d6 plus a flat 2 |
| `2d8-1` | two d8 minus 1 |
| `1d6+1d4+3` | several groups and modifiers in one expression |
| `4d6kh3` | roll four d6, keep the highest three |
| `2d20kl1` | roll two d20, keep the lowest one (disadvantage) |
| `2d20kh1` | roll two d20, keep the highest one (advantage) |
| `7` | a plain number; a flat modifier with no dice at all |

Case and spaces do not matter, so `2D6 + 3` works. Each group can be added or subtracted: `2d10-d4` is allowed.

### Limits

Up to 100 dice in one group and 2 to 1,000 sides per die. You cannot keep more dice than you rolled. Anything outside the grammar, such as `3d`, `abc`, or `3d6*2`, produces a short message in the result area instead of a crash, and nothing is added to the history. Multiplication, division, exploding dice and rerolls are not supported.

## Reading the result

The large number is the total. Underneath is the breakdown. For `3d6+2` it might read `[3,5,3]+2`, meaning the dice came up 3, 5 and 3 and the modifier added two. With keep rules, the breakdown lists all the dice and then the ones that counted, for example `[7,20 keep 20]`. This is meant to let a game master check the working rather than trust the total.

## Buttons

A row of quick buttons, d4 through d100, rolls one die of that size immediately: d4, d6, d8, d10, d12, d20 and d100. They overwrite the expression box with the matching `1dN` and roll.

## History

Every successful roll is added to the list at the bottom, newest on top, with time, expression, total and breakdown. Double-click any line to put its expression back in the box and roll it again, which is handy for repeated attacks or damage rolls. The list shows the latest 50 rolls and up to 100 are stored. **Clear history** empties it.

## Keyboard

| Keys | What it does |
|---|---|
| Enter | Roll the expression in the box |
| Ctrl+R | Roll from anywhere in the window |
| Ctrl+L | Focus the expression box and select its text |
| Alt+1 ... Alt+7 | Quick roll d4, d6, d8, d10, d12, d20, d100 in that order |
| Ctrl+Backspace | Clear history |
| Ctrl+Q | Save and quit |

## Typical uses

- **Combat round.** Type `1d20+5` for the attack, and when it hits, `2d6+3` for damage. Double-click the history line to repeat either without retyping.
- **Character creation.** Roll `4d6kh3` six times in a row. The breakdown shows the dropped die so everyone at the table can see it.
- **Board games and house rules.** Quick buttons cover the common dice; for oddities such as a d7 write `1d7`.
- **Quick decisions.** `d2` is a coin flip, `d100` is a percentage chance.

## Getting started

Needs Python 3.8+ with tkinter and nothing else.

```
python3 app.py
```

The release file works the same way: `python3 dicey.pyz`.

## What is stored

Your roll history, in `history.json`:

- Linux and macOS: `~/.config/dicey/history.json`
- Windows: `%APPDATA%\dicey\history.json`

Each record holds the expression, total, breakdown and time of day. The file is rewritten after every roll. If it is missing or damaged, dicey simply starts with an empty list. The expression box is not remembered between sessions and always opens on `1d20`.

## Behaviour details

A roll with a keep rule applies it to that dice group only, so in `4d6kh3+1d4` just the d6 group is trimmed. Negative totals are possible, for instance `1d4-10`, and are shown as they are. The expression stored in history is exactly what you typed, apart from trimmed spaces, so double-clicking reproduces it faithfully.

## Fairness

Every die is generated with Python's `random.randint`, seeded by the operating system when the program starts. Each die is independent and uniform. There is no weighting, no streak correction and no hidden state, so a run of ones is exactly as likely as it would be at a real table.

## Window layout

The expression box sits at the top with the Roll button beside it, the quick buttons come next, then the big total and its breakdown, and the history fills the rest of the window. The window can be resized and the history grows or shrinks to fit. A very large total, such as 100d1000, still fits because the number is simply centred in the available width.

## Known gaps

- No saved macros such as "Longsword attack".
- No arithmetic beyond addition and subtraction.
- History only keeps the time of day, not the date.
- No roll sound or animation.
- Totals are integers; a d1 is rejected because it is not a die.
- Very long expressions are scrolled out of view in the breakdown line, which wraps rather than truncates.

## FAQ

**Does `d6` mean one die?**
Yes. A missing count is read as one.

**Can I roll percentile dice?**
Use `d100`, or the d100 button. There is no tens-and-units pair.

**How do I roll with advantage?**
Write `2d20kh1`, and add a modifier if you need one: `2d20kh1+5`.

**Why did my history vanish?**
Either you cleared it or the file was removed. Backing up `history.json` keeps a copy.

## Future

- Named, saved roll presets.
- Roll tallies and a distribution chart.
- Exploding and rerolled dice.
- Copy result to clipboard.

## License

MIT, see LICENSE.
