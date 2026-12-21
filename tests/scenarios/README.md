# Test scenarios for the remake

Scenario scripts are run by Ambermoon.net (branch `aa4-fixes`) with `--script`:

```
python tools/ambtools/make_testdata.py <dir>
Ambermoon.net --data <dir>/Amberfiles --skip-intro --load 0 --script tests/scenarios/morag_riddle_1_happy_path.txt
```

`--load 0` starts from the initial savegame without the start event on the first map.
Each check prints `PASS`/`FAIL`, at the end a summary like
`Script finished: 19 of 19 checks passed, 0 failed.` is printed to stdout.

## Commands (one per line, `#` starts a comment)

| Command | Meaning |
|---|---|
| `wait <ms>` | wait |
| `waitidle [timeout ms]` | wait until no window/popup is open |
| `cheat <command>` | cheat console command, e.g. `teleport 484 16 26 left`, `give 551 2` |
| `useitem <item>` | use an item of the active party member like via the inventory (consumption and map events included) |
| `key <key>` | press a key (Ambermoon `Key` name) |
| `click <x> <y> [right]` | click at window pixel coordinates (same as screenshot coordinates) |
| `dismiss` | close an open popup |
| `dismissall [timeout ms] [quiet ms]` | close popups until nothing happened for `quiet` ms (default 1500), fail after `timeout` ms (default 15000) |
| `screenshot <name>` | save `Screenshots/<name>.png` next to the executable |
| `state` | print map, position, window, popup and battle state |
| `var <index> [0\|1]` | print/check a global variable |
| `eventbit <map> <chain> [0\|1]` | print/check the event bit of a chain (1-based, 1 = deactivated) |
| `count <item> [amount]` | print/check the amount of an item in the party |
| `waitbattle [timeout ms]` | wait until a battle starts, presses Return on popups meanwhile ("Wollt ihr kämpfen?" → Ja) |
| `yes` | answer a decision popup with yes (Return) |
| `closewindow` | close the current window like the exit button (e.g. battle loot) |
| `battlebg [index]` | print/check the combat background of the active battle |
| `battlegroup [index]` | print/check the monster group of the active battle |
| `log <text>` | print text |
| `exit` | close the game (add a short `wait` before if a screenshot was taken) |

## MORAG riddle (map 484)

| Script | Case | Result 2026-10-06 |
|---|---|---|
| `morag_riddle_1_happy_path.txt` | M O R A G in the correct storages | 19/19 |
| `morag_riddle_2_wrong_order.txt` | O M R A G, reset and letters back, then solvable again | 25/25 |
| `morag_riddle_3_correct_letter_closed_storage.txt` | correct letter again on its closed storage (1-4) | 20/20 |
| `morag_riddle_3b_correct_letter_closed_storage_5.txt` | same for storage 5 | 7/7 |
| `morag_riddle_4_wrong_letter_closed_storage.txt` | wrong letters on closed storages | 16/16 |

Negative control: scripts 3 and 3b fail with the map data before the fix (`6c355c40^`), the letters are lost.

## Combat backgrounds

| Script | Case | Result 2026-10-06 |
|---|---|---|
| `combat_background_ancient_city.txt` | Monster in map 483 uses background 13 (char tile flags), event battle in 484 uses the labdata 44 default (4) | 2/2 |

Background 13 is rendered as the desert graphic (13) only with the remake fix in `CombatBackgrounds.AdvancedReplacements3D` (branch `aa4-fixes`). Before it showed graphic 1.

## Bandit house passage (map 274)

| Script | Case | Result 2026-10-07 |
|---|---|---|
| `bandit_house_passage.txt` | Enter from map 141, pull the lever in the left fireplace, pass the archway (`cheat berserk` removes the bandits), then try all steps around the opened passage | exploration, no checks |

Observed in the remake: after the lever (11,7), (10,6), (11,6) and (12,6) are walkable, (10,7) and (12,7) block.
The lever's tile changes (to 50/52) set the background tile, so the curved wall pieces 666-669 stay
visible and the player stands half behind them on (10,6)/(12,6). Before the lever (10,6)/(12,6) can be
entered from the upper room (which is also reachable from map 276).

## Central temple ring puzzle (map 485)

| Script | Case | Result 2026-12-13 |
|---|---|---|
| `central_temple_ring_puzzle.txt` | arrival over the 483 stairs, monitor (text, question, miniature map, automap with the lightning as traps), a map monitor (24,10), switches A/B turn the rings, lightning hurts and pushes back, lever 4 removes lightning, lever 5 adds the purple lightning and removes the monitor, used levers and the monitor deactivate their chains (event bits), the teleporters are off until the podest took the plates | 11/11 (2026-12-19) |
| `central_temple_podest.txt` | teleporters off at the start, eye and hand on the podest, plates can't be used in front of the podest, inserting the four plates on its tile (consumed, glob vars 490-493), finale (podest sunk, glob var 494, event bit of chain 61), the teleporters work, portal 3 without and with the grey portal stone | 12/12 (2026-12-19) |
| `city_west_stairs.txt` | stairs (8,10) and (8,30) of map 483 to 484 (8,9) and (8,22) and back, compare the positions printed by `state` | correct (2026-12-19) |

Runs with `cheat godmode`: the lightning (50-74 damage) kills the single level 1 hero of the initial savegame.
`key Up` does not move the party in 3D, so the tile events are started with `trigger x y Move` / `Hand`.

## Airship sabotage (maps 479, 481, 454, 486)

| Script | Case | Result 2026-12-19 |
|---|---|---|
| `airship_sabotage.txt` | free S'Ebi (479), he joins in the hideout (481), S'Eren explains the plan, board the airship in the hangar (454), hints at the steering while guards are alive / the deck is open, guards, bomb, explosion, steering (6,3), landing on 521, reward | 15/15 |

Negative control: with the map data before the fix (`26da832a`) the last part fails, nothing happens at the steering and var 468 stays 0.
The rebels only speak moranian, so the script uses `cheat netsrak`. The guards are beaten with the win cheat.

## Random battles on the Morag world maps (513, 515, 516, 518, 522, 523, 526, 528)

| Script | Case | Result 2026-12-21 |
|---|---|---|
| `morag_random_battles.txt` | walking with the arrow keys through a nest on 515 starts group 86, tiles outside the nests start nothing, on every map one nest of each group starts the right battle group (86, 155, 174, 175) | 16/16 |

Needs the script command `battlegroup` (Ambermoon.net master, 2026-12-21). The nests trigger with 10% per step, so
the script triggers each nest tile up to 60 times; the chance that no battle starts is below 0.2%.
