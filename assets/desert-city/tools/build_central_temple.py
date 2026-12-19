"""Builds the ring puzzle of the central temple (map 485) from Robert's sketch AncientCity02.jpg.

The script can be run again: it rebuilds the events of map 485 (keeping chains 1-6), the extra labdata 44 entries,
the lightning texture in 2Object3D, the monitor overlay and the map texts.

Puzzle:
- Ring A (wall ring at distance 8 from the centre) has one gap and turns counter-clockwise (switch A, wall (16,4)).
- Ring B (distance 6) has two neighbouring gaps (north and west at the start) and turns clockwise (switch B,
  wall (14,18)).
- Five floor levers toggle lightning groups (orange = on at the start, lever off removes them; purple = off at the
  start, lever 5 adds them). Lever 5 also removes the monitor wall (14,11), the entrance of the inner room.
- Every lightning tile shows three lightnings. Tiles in the middle of a line of three block movement (no jumping
  into the middle), the others hurt the party (trap, 50 base damage) and teleport it back to the side it came from.
- The monitor (14,11) shows the riddle text, asks whether you understood it and then shows a miniature map; later
  interactions show the map. Lever 5 removes the monitor and deactivates its chain (event bit).
- Seven more monitors (MAP_MONITORS) show the miniature map from the start and open the automap (one shared chain).
- The automap of 485 is fully explored in the initial savegame (Save.00/Automap.amb).
- Labdata 44 is shared with map 484 (ancient building): the ceiling lamps there (LAMPS_484) are placed here too.

- The podest (14,14) in the middle of the inner room takes the four coloured plates (items 547-550) in any order and
  removes them. The fourth plate makes the podest sink into the floor and the three teleporters appear.

Global variables 480-494 (see GLOBAL_VARS).
"""
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'ambtools'))
sys.path.insert(0, os.path.join(REPO, 'assets', 'Temples', 'tools'))
import ambcontainer as amb  # noqa: E402
import build_prototype as bp  # noqa: E402
import labdata as ld  # noqa: E402
import mapmodel as mm  # noqa: E402
import textures as tx  # noqa: E402

DATA = bp.DATA
EN_TEXTS = bp.EN_TEXTS
MAP = 485
LAB = 44
bp.WORK = os.path.join(os.environ.get('TEMP', HERE), 'central_temple_work')

# ------------------------------------------------------------------ labdata 44 additions
BASE_OBJECTS, BASE_GROUPS, BASE_WALLS = 11, 17, 17
LIGHTNING_TEX = 356                     # 4 frames 16x61, from 3Object3D (ancient area labdata 19, object 23)
LEVER_TEX_OFF, LEVER_TEX_ON = 139, 140  # floor lever (labdata 5 objects 16/17)
OBJ_LIGHTNING_WALK = struct.pack('>IHBBBBHH', 0x40000100, LIGHTNING_TEX, 4, 0, 16, 61, 144, 341)
OBJ_LIGHTNING_BLOCK = struct.pack('>IHBBBBHH', 0x40000080, LIGHTNING_TEX, 4, 0, 16, 61, 144, 341)
OBJ_LEVER_OFF = struct.pack('>IHBBBBHH', 0x40000080, LEVER_TEX_OFF, 1, 0, 48, 32, 144, 96)
OBJ_LEVER_ON = struct.pack('>IHBBBBHH', 0x40000080, LEVER_TEX_ON, 1, 0, 48, 32, 144, 96)
LIGHTNING_SPOTS = [(133, 368, 0), (416, 281, 0), (210, 128, 0)]     # like group 30 of labdata 19
G_LIGHTNING, G_LIGHTNING_BLOCK, G_LEVER_OFF, G_LEVER_ON = 18, 19, 20, 21
LAMP_TEX = 262                          # ceiling lamp 32x32, from 3Object3D (labdata 10/12/19 hang it at the ceiling)
OBJ_LAMP = struct.pack('>IHBBBBHH', 0x00000100, LAMP_TEX, 1, 0, 32, 32, 96, 96)
LAMP_Z = 420 - 96                       # top at the ceiling (wall height of labdata 44 is 420)
G_LAMP = 22
PODEST_TEX, PODEST_BASE_TEX, PODEST_TOP_TEX = 360, 361, 417     # podest of the ancient vault (380, labdata 40, group 9), own top
PODEST_HEIGHT = 66                      # 99 in the vault, but there the walls are lower (270 instead of 420), the top would be at eye level
OBJ_PODEST_TOP = struct.pack('>IHBBBBHH', 0xe0000088, PODEST_TOP_TEX, 1, 20, 32, 32, 96, 96)
OBJ_PODEST = struct.pack('>IHBBBBHH', 0xe0000080, PODEST_TEX, 1, 20, 32, 33, 96, PODEST_HEIGHT)
OBJ_PODEST_BASE = struct.pack('>IHBBBBHH', 0xe0000308, PODEST_BASE_TEX, 1, 0, 32, 32, 96, 96)
G_PODEST = 23
PODEST_SUNK_TEX, G_PODEST_SUNK = 418, 24        # its top in the floor after the podest has sunk (texture 362 with the four slots)
OBJ_PODEST_SUNK = struct.pack('>IHBBBBHH', 0xe0000308, PODEST_SUNK_TEX, 1, 0, 32, 32, 96, 96)
W_MONITOR_TEXT = 113                    # screen with text (overlay 129)
W_MONITOR_MAP = 118                     # new: screen with the miniature of map 485 (overlay 159)
OVL_MONITOR_MAP = 159
W_PLAIN, W_ARCH = 101, 103
# round switch of the rings with four lever positions, clockwise: walls 119-122 with the overlays 160-163
RING_SWITCH = ['up_left', 'up_right', 'down_right', 'down_left']
W_RING_SWITCH, OVL_RING_SWITCH = 119, 160
G_TELEPORTER = 5

# ------------------------------------------------------------------ global variables
V_LEVER = {1: 480, 2: 481, 3: 482, 4: 483, 5: 484}
V_A0, V_A1, V_B0, V_B1 = 485, 486, 487, 488
V_MONITOR = 489
V_PLATE = {547: 490, 548: 491, 549: 492, 550: 493}      # yellow, blue, green, red
V_PORTALS = 494
GLOBAL_VARS = {
    480: 'Central temple (485): floor lever 1 (10,7) on, lightning group 1 off',
    481: 'Central temple (485): floor lever 2 (18,21) on, lightning group 2 off',
    482: 'Central temple (485): floor lever 3 (7,18) on, lightning group 3 off',
    483: 'Central temple (485): floor lever 4 (18,7) on, lightning group 4 off',
    484: 'Central temple (485): floor lever 5 (18,14) on, monitor wall (14,11) removed, lightning group 5 on',
    485: 'Central temple (485): position of ring A, bit 0 (0 N, 1 W, 2 S, 3 E; counter-clockwise)',
    486: 'Central temple (485): position of ring A, bit 1',
    487: 'Central temple (485): position of ring B, bit 0 (0 N+W, 1 E+N, 2 S+E, 3 W+S; clockwise)',
    488: 'Central temple (485): position of ring B, bit 1',
    489: 'Central temple (485): monitor (14,11) read, shows the miniature map',
    490: 'Central temple (485): yellow plate (547) in the podest (14,14)',
    491: 'Central temple (485): blue plate (548) in the podest (14,14)',
    492: 'Central temple (485): green plate (549) in the podest (14,14)',
    493: 'Central temple (485): red plate (550) in the podest (14,14)',
    494: 'Central temple (485): podest sunk, the three teleporters are active',
}

# ------------------------------------------------------------------ layout
SWITCH_A, SWITCH_B, MONITOR, PORTAL3 = (16, 4), (14, 18), (14, 11), (14, 16)
PORTAL1, PORTAL2, PODEST = (12, 14), (16, 14), (14, 14)
MAP_MONITORS = [(24, 10), (4, 10), (4, 18), (24, 18), (12, 4), (12, 24), (16, 24)]   # show the map from the start, stay
NEW_WALLS = [(14, 17), (13, 18), (15, 18)]     # the south door of the inner room is gone, walls beside switch B
RING_A = [(14, 6), (6, 14), (14, 22), (22, 14)]     # gap positions in turning order (counter-clockwise)
RING_B = [(14, 8), (20, 14), (14, 20), (8, 14)]     # gap positions in turning order (clockwise)
LEVERS = {1: (10, 7), 2: (18, 21), 3: (7, 18), 4: (18, 7), 5: (18, 14)}
LIGHTNINGS = {      # group: (lever or None for permanent, purple = off at the start, tiles)
    'N4': (4, False, [(9, 5), (10, 5), (11, 5)]),
    'N2': (2, False, [(17, 5), (18, 5), (19, 5)]),
    'NW7': (None, False, [(11, 7), (12, 7), (13, 7)]),
    'NE7': (None, False, [(15, 7), (16, 7), (17, 7)]),
    'NI4': (4, False, [(12, 9), (11, 10), (12, 10)]),
    'NE': (None, False, [(15, 9), (16, 9), (15, 10), (16, 10), (17, 10), (17, 11), (18, 11), (18, 12), (19, 12)]),
    'W4N': (4, False, [(5, 11), (5, 12), (5, 13)]),
    'W4S': (4, False, [(5, 15), (5, 16), (5, 17)]),
    'E3': (3, False, [(21, 11), (21, 12), (21, 13)]),
    'E2': (2, False, [(23, 11), (23, 12), (23, 13)]),
    'E1': (1, False, [(21, 15), (21, 16), (21, 17)]),
    'E3S': (3, False, [(23, 15), (23, 16), (23, 17)]),
    'W7': (None, False, [(7, 15), (7, 16), (7, 17)]),
    'SE': (None, False, [(18, 16), (19, 16), (17, 17), (18, 17), (16, 18), (17, 18), (15, 19), (16, 19)]),
    'S2': (2, False, [(11, 21), (12, 21), (13, 21)]),
    'S7': (None, False, [(15, 21), (16, 21), (17, 21)]),
    'S4': (4, False, [(11, 23), (12, 23), (13, 23)]),
    'S3': (3, False, [(15, 23), (16, 23), (17, 23)]),
    'W2x2': (4, False, [(9, 14), (10, 14), (9, 15), (10, 15)]),      # behind the west gap of ring B, see FORCE_ENTRY
    'P5NW': (5, True, [(10, 11), (11, 11), (9, 12), (10, 12)]),
    'P5SW': (5, True, [(10, 17), (11, 17), (11, 18)]),
}
# tiles that block although they have an entry (jumping from (13,10) over (12,10) would land there and be teleported
# to the other side of the group)
FORCE_BLOCK = {(11, 10)}
# tiles with a fixed target (entry tile, facing): the 2x2 block behind the west gap of ring B can only be reached from
# the gap before lever 4 is used (the levers lock), so all four tiles push the party back to (8,14)
FORCE_ENTRY = {(9, 14): ((8, 14), 1), (10, 14): ((8, 14), 1), (9, 15): ((8, 14), 1), (10, 15): ((8, 14), 1)}
# tiles that had lightning in an earlier build (become floor again, unless a lightning group uses them)
FORMER_LIGHTNING = [(12, 5), (13, 5)]

DIRS = {(0, -1): 0, (1, 0): 1, (0, 1): 2, (-1, 0): 3}

TEXTS = {
    3: ('"ZWEI KREISE DREHEN SICH UM EINEN."^"FINDET EUREN WEG IN DAS INNERE DES KLEINEN."',
        '"TWO CIRCLES TURN AROUND ONE MORE."^"FIND YOUR WAY TO THE SMALL ONE\'S CORE."'),
    4: ('HABT IHR VERSTANDEN?', 'DID YOU UNDERSTAND?'),
    6: ('DER HEBEL GLEITET AUF DIE ANDERE SEITE UND RASTET MIT EINEM LAUTEN KLACKEN EIN. ~LEAD~ KANN IHN NICHT MEHR '
        'ZURÜCKBEWEGEN. DAFÜR HÖRT IHR, WIE DAS KNISTERN DER BLITZE LEISER WIRD.',
        'THE LEVER SLIDES TO THE OTHER SIDE AND LOCKS INTO PLACE WITH A LOUD CLACK. ~LEAD~ CANNOT MOVE IT BACK, BUT '
        'YOU HEAR THE CRACKLING OF THE LIGHTNING FADE.'),
    7: ('DER HEBEL GLEITET AUF DIE ANDERE SEITE UND RASTET MIT EINEM LAUTEN KLACKEN EIN. ~LEAD~ KANN IHN NICHT MEHR '
        'ZURÜCKBEWEGEN. DAS KNISTERN DER BLITZE SCHWILLT AN, UND AUS DER MITTE DES TEMPELS DRINGT DAS SCHABEN VON '
        'STEIN AUF STEIN.',
        'THE LEVER SLIDES TO THE OTHER SIDE AND LOCKS INTO PLACE WITH A LOUD CLACK. ~LEAD~ CANNOT MOVE IT BACK. THE '
        'CRACKLING OF THE LIGHTNING SWELLS, AND FROM THE HEART OF THE TEMPLE COMES THE GRINDING OF STONE ON STONE.'),
    5: ('DAS PORTAL FLACKERT KURZ AUF, DOCH NICHTS GESCHIEHT. ES SCHEINT NOCH NICHT BEREIT ZU SEIN.^^'
        '(DIESES PORTAL WIRD IN EPISODE 5 GEÖFFNET.)',
        'THE PORTAL FLICKERS BRIEFLY, BUT NOTHING HAPPENS. IT DOES NOT SEEM TO BE READY YET.^^'
        '(THIS PORTAL WILL OPEN IN EPISODE 5.)'),
    8: ('~LEAD~ BEGUTACHTET DAS PODEST IN DER MITTE DES RAUMES EINE WEILE LANG UND MEINT DANN:^^'
        '"ICH SEHE HIER VIER SCHLITZE. VIELLEICHT SOLLTEN WIR DIE FARBIGEN PLATTEN HINEINSTECKEN."',
        '~LEAD~ EXAMINES THE PEDESTAL IN THE MIDDLE OF THE ROOM FOR A WHILE AND THEN SAYS:^^'
        '"I CAN SEE FOUR SLOTS HERE. MAYBE WE SHOULD INSERT THE COLOURED PLATES."'),
    9: ('~INVN~ STECKT DIE PLATTE IN EINEN DER SCHLITZE. SIE GLEITET HINEIN UND RASTET MIT EINEM LEISEN KLICKEN EIN.',
        '~INVN~ INSERTS THE PLATE INTO ONE OF THE SLOTS. IT SLIDES IN AND LOCKS INTO PLACE WITH A SOFT CLICK.'),
    10: ('ALS ~INVN~ DIE LETZTE PLATTE EINSTECKT, ERTÖNT TIEF IM INNEREN DES PODESTES EIN DUMPFES KLACKEN. EINEN '
         'AUGENBLICK LANG IST ES STILL, DANN BEGINNT PLÖTZLICH DER GANZE RAUM ZU BEBEN.',
         'AS ~INVN~ INSERTS THE LAST PLATE, A DULL CLACK SOUNDS DEEP INSIDE THE PEDESTAL. FOR A MOMENT ALL IS SILENT, '
         'THEN THE WHOLE ROOM SUDDENLY BEGINS TO QUAKE.'),
    11: ('DAS PODEST IST LANGSAM IM BODEN VERSUNKEN. KAUM WAR ES VERSCHWUNDEN, SIND MIT EINEM LAUTEN KNISTERN DREI '
         'PORTALE IM RAUM ENTSTANDEN.',
         'THE PEDESTAL HAS SLOWLY SUNK INTO THE FLOOR. AS SOON AS IT WAS GONE, THREE PORTALS APPEARED IN THE ROOM WITH '
         'A LOUD CRACKLE.'),
}


# ------------------------------------------------------------------ events
ev, word = bp.ev, bp.word


def cond_var(var, value):
    return word(word(ev(0x0d, 0x00, value), 6, var), 8, 0xffff)


def set_var(var, value):
    return word(ev(0x0e, 0x00, value), 6, var)


def change_tile(x, y, t):
    return word(word(ev(0x0a, x, y), 6, t), 8, 0)


def dyn_tile(x, y, var, off, on):
    e = ev(0x1e, x, y)
    e[3:5] = struct.pack('>H', var)
    e[5:8] = ((off << 12) | on).to_bytes(3, 'big')
    return word(e, 8, 0)


def toggle(var, off, on):
    e = ev(0x1d)
    e[1:6] = (var << 30).to_bytes(5, 'big')
    return word(word(e, 6, off), 8, on)


def teleport(x, y, d, transition=1, target=MAP):
    return word(ev(0x01, x, y, d, 0xff, transition), 6, target)


def delay(ms):
    return word(ev(0x19), 6, ms)


def shake(n):
    return word(ev(0x1b), 6, n)


def music(song):
    return ev(0x14, 0, song)


def cond_use_item(item):
    return word(word(ev(0x0d, 0x07, 1), 6, item), 8, 0xffff)


def cond_has_item(item):
    return word(word(ev(0x0d, 0x06, 1, 1), 6, item), 8, 0xffff)


def remove_item(item):
    return word(ev(0x0e, 0x06, 0, 1), 6, item)


def text(n, trigger=3):
    return ev(0x04, 0xff, trigger, 0, 0, n)


HAND = word(ev(0x0d, 0x0e, 1), 8, 0xffff)
EYE_OR_HAND = word(word(ev(0x0d, 0x17, 1), 6, 3), 8, 0xffff)
TRAP = ev(0x06, 0x00, 0x01, 0x03, 50)        # no ailment, whole party, both genders, 50 base damage
EYE = word(ev(0x0d, 0x14, 1), 8, 0xffff)


class Chain:
    """Events with markers. Markers refer to the event before them: ('else', label) sets the false jump of a
    condition, ('goto', label) its next event, ('end',) ends the chain there. ('label', name) names the next event.
    Without a marker an event continues with the following one."""

    def __init__(self, automap, *tiles):
        self.automap, self.tiles, self.items = automap, list(tiles), []

    def add(self, *items):
        self.items += items
        return self

    def build(self, base):
        events, labels, nexts, elses = [], {}, {}, {}
        for it in self.items:
            if isinstance(it, tuple):
                kind = it[0]
                if kind == 'label':
                    labels[it[1]] = len(events)
                elif kind == 'else':
                    elses[len(events) - 1] = it[1]
                elif kind == 'goto':
                    nexts[len(events) - 1] = it[1]
                elif kind == 'end':
                    nexts[len(events) - 1] = None
            else:
                events.append(bytearray(it))
        for i, e in enumerate(events):
            if i in nexts:
                n = nexts[i]
                e[10:12] = b'\xff\xff' if n is None else struct.pack('>H', base + labels[n])
            else:
                e[10:12] = struct.pack('>H', base + i + 1) if i + 1 < len(events) else b'\xff\xff'
            if i in elses:
                e[8:10] = struct.pack('>H', base + labels[elses[i]])
        return events


def ring_switch_wall(state, clockwise):
    """Both levers start at the upper left. The one of ring B points between the two gaps of the ring."""
    return W_RING_SWITCH + (state if clockwise else -state % 4)


def ring_chain(switch, gaps, v0, v1, two_gaps):
    """Turns a ring by one step. State s = v1 * 2 + v0, gap(s) = gaps[s] (and gaps[s - 1] with two gaps).
    The lever of the switch turns along with the ring."""
    c = Chain(7, switch).add(HAND)

    def step(s):
        closing = gaps[(s - 1) % 4] if two_gaps else gaps[s]
        opening = gaps[(s + 1) % 4]
        n = (s + 1) % 4
        return [change_tile(*switch, ring_switch_wall(n, two_gaps)), change_tile(*closing, W_PLAIN),
                change_tile(*opening, 0), set_var(v0, n & 1), set_var(v1, n >> 1)]

    c.add(cond_var(v1, 1), ('else', 'b1_0'),
          cond_var(v0, 1), ('else', 's2'),
          *step(3), ('end',),
          ('label', 's2'), *step(2), ('end',),
          ('label', 'b1_0'), cond_var(v0, 1), ('else', 's0'),
          *step(1), ('end',),
          ('label', 's0'), *step(0))
    return c


def lightning_tiles():
    """{tile: (group, lever, purple, entry or None)} with the entry side (None = blocking middle tile)."""
    owner = {t: g for g, (_, _, ts) in LIGHTNINGS.items() for t in ts}
    res = {}
    for g, (lever, purple, ts) in LIGHTNINGS.items():
        for t in ts:
            x, y = t
            entries = []
            for n in ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)):
                if n in BLOCKED or n in LEVERS.values():
                    continue
                if n in owner:
                    og = owner[n]
                    ol, op, _ = LIGHTNINGS[og]
                    if og == g or ol is None or (ol == lever and op == purple):
                        continue
                entries.append(n)
            assert len(entries) <= 1 or t in FORCE_BLOCK or t in FORCE_ENTRY, (t, entries)
            if t in FORCE_ENTRY:
                res[t] = (g, lever, purple, FORCE_ENTRY[t][0])
            else:
                res[t] = (g, lever, purple, None if t in FORCE_BLOCK or not entries else entries[0])
    return res


MONITOR_CHAIN = 9                       # 1-based chain index of monitor_chain (6 kept chains, ring A, ring B, monitor)
LEVER_CHAINS = {n: 11 + n for n in range(1, 6)}     # after the map monitors (10) and portal 3 (11)


def event_bit(map_index, chain):
    """Deactivates a chain like the original EventBit actions (bit (map - 1) * 64 + chain - 1, only chains 1-64)."""
    assert 1 <= chain <= 64
    return word(ev(0x0e, 0x01, 0x01), 6, (map_index - 1) * 64 + chain - 1)


def lever_chain(n, tiles):
    """The levers lock after one use (text 6, lever 5 text 7): the event bit deactivates their chain, so the automap
    only shows the levers which are still open as special. Lever 5 also removes the monitor (14,11) and deactivates
    its chain (otherwise the automap still shows it as special)."""
    c = Chain(7, LEVERS[n]).add(HAND, change_tile(*LEVERS[n], G_LEVER_ON), set_var(V_LEVER[n], 1),
                                event_bit(MAP, LEVER_CHAINS[n]))
    for t, (g, lever, purple, entry) in sorted(tiles.items()):
        if lever != n:
            continue
        shown = G_LIGHTNING if entry else G_LIGHTNING_BLOCK
        c.add(dyn_tile(*t, V_LEVER[n], 0 if purple else shown, shown if purple else 0))
    if n == 5:
        c.add(dyn_tile(*MONITOR, V_LEVER[5], W_MONITOR_MAP, 0), event_bit(MAP, MONITOR_CHAIN))
    return c.add(text(7 if n == 5 else 6))


def lightning_chain(t, lever, purple, entry):
    c = Chain(0, t)
    if lever is not None:
        c.add(cond_var(V_LEVER[lever], 1 if purple else 0))
    d = FORCE_ENTRY[t][1] if t in FORCE_ENTRY else DIRS[(t[0] - entry[0], t[1] - entry[1])]
    return c.add(TRAP, teleport(*entry, d))


def monitor_chain():
    return Chain(7, MONITOR).add(
        EYE_OR_HAND, cond_var(V_MONITOR, 0), ('else', 'map'),
        text(3), word(ev(0x13, 4), 8, 0xffff), word(ev(0x19), 6, 300),
        change_tile(*MONITOR, W_MONITOR_MAP), set_var(V_MONITOR, 1), ('end',),
        ('label', 'map'), ev(0x1c, 0x08))          # automap with traps (the lightning)


def map_monitors_chain():
    """The other monitors: always the miniature map (wall 118), eye or hand opens the automap with traps."""
    return Chain(7, *MAP_MONITORS).add(EYE_OR_HAND, ev(0x1c, 0x08))


GREY_PORTAL_STONE = 562


def portal3_chain():
    """Pushes the party back like portal 2 without its stone (text 1). With the grey portal stone (it is kept) there is
    the hint to episode 5 (text 5) instead."""
    return Chain(0, PORTAL3).add(
        cond_var(V_PORTALS, 1), cond_has_item(GREY_PORTAL_STONE), ('else', 'no stone'), text(5, 1), ('goto', 'back'),
        ('label', 'no stone'), text(1, 1), ('label', 'back'), teleport(PORTAL3[0], PORTAL3[1] - 1, 2))


# the last chain, so the other chain indices (event bits) don't change. The podest is smaller than its tile, so the party
# can step on the tile in both engines and use the plates there (like in the ancient vault)
PODEST_CHAIN = 61


def podest_chain():
    """Eye: hint text. Using a plate removes it. The first event must be a cursor condition with an else branch, the
    Amiga only then looks for a use item condition. The fourth plate activates the teleporters."""
    c = Chain(7, PODEST).add(EYE, ('else', 'use547'), text(8), ('end',))
    items = sorted(V_PLATE)
    for i, item in enumerate(items):
        c.add(('label', 'use%d' % item), cond_use_item(item))
        if i + 1 < len(items):
            c.add(('else', 'use%d' % items[i + 1]))
        c.add(remove_item(item), set_var(V_PLATE[item], 1), ('goto', 'check'))
    c.add(('label', 'check'))
    for item in items:
        c.add(cond_var(V_PLATE[item], 1), ('else', 'inserted'))
    c.add(set_var(V_PORTALS, 1), event_bit(MAP, PODEST_CHAIN), music(29), text(10), music(255), shake(12), delay(300), shake(20), change_tile(*PODEST, G_PODEST_SUNK), shake(8), delay(600))
    for p in (PORTAL1, PORTAL2, PORTAL3):
        c.add(change_tile(*p, G_TELEPORTER), delay(350))
    c.add(text(11), ('end',),
          ('label', 'inserted'), text(9))
    return c


# ------------------------------------------------------------------ map 485
def chain_events(m, head):
    """All events of an existing chain (with branches) as {old index: event}."""
    res, stack = {}, [head]
    while stack:
        i = stack.pop()
        while i != 0xffff and i not in res:
            e = m.events[i]
            res[i] = bytearray(e)
            if e[0] in (13, 26, 19, 15, 2) and mm.w(e, 8) != 0xffff:
                stack.append(mm.w(e, 8))
            i = mm.nxt(e)
    return res


def tile_index(m, x, y):
    return ((y - 1) * m.w + x - 1) * 2


BLOCKED = set()


def build_map(raw):
    m = mm.parse(raw)
    assert m.w == 27 and m.h == 27 and m.header[6] == LAB
    # keep chains 1-6 (tower top teleporter, portal 2, the four stairs)
    keep = m.heads[:6]
    events, heads, automap = [], [], []
    for k, head in enumerate(keep):
        old = chain_events(m, head)
        remap = {o: len(events) + i for i, o in enumerate(sorted(old))}
        for o in sorted(old):
            e = old[o]
            if mm.nxt(e) != 0xffff:
                mm.set_next(e, remap[mm.nxt(e)])
            if e[0] in (13, 26, 19, 15, 2) and mm.w(e, 8) != 0xffff:
                e[8:10] = struct.pack('>H', remap[mm.w(e, 8)])
            events.append(e)
        heads.append(remap[head])
        automap.append(0 if k < 2 else m.automap[k])    # teleporters: the object group 5 has the automap type
        if k < 2:                                       # only active once the podest is gone
            first = events[remap[head]]
            if not (first[0] == 0x0d and first[1] == 0 and mm.w(first, 6) == V_PORTALS):
                e = cond_var(V_PORTALS, 1)
                mm.set_next(e, remap[head])
                heads[-1] = len(events)
                events.append(e)
    kept_tiles = {}
    for y in range(1, 28):
        for x in range(1, 28):
            i = tile_index(m, x, y)
            if 0 < m.tiles[i + 1] <= 6:
                kept_tiles[(x, y)] = m.tiles[i + 1]
            m.tiles[i + 1] = 0

    def set_tile(x, y, t):
        m.tiles[tile_index(m, x, y)] = t

    # walls, switches, monitor, teleporter, ring gaps at the start (A: north, B: north + west)
    for c in NEW_WALLS:
        set_tile(*c, W_PLAIN)
    for c in FORMER_LIGHTNING:
        set_tile(*c, 0)
    set_tile(*SWITCH_A, W_RING_SWITCH)
    set_tile(*SWITCH_B, W_RING_SWITCH)
    set_tile(*MONITOR, W_MONITOR_TEXT)
    for c in MAP_MONITORS:
        assert m.tiles[tile_index(m, *c)] in (W_PLAIN, W_MONITOR_MAP), c
        set_tile(*c, W_MONITOR_MAP)
    for c in (PORTAL1, PORTAL2, PORTAL3):           # appear when the podest has sunk
        set_tile(*c, 0)
    set_tile(*PODEST, G_PODEST)
    for i, c in enumerate(RING_A):
        set_tile(*c, 0 if i == 0 else W_PLAIN)
    for i, c in enumerate(RING_B):
        set_tile(*c, 0 if i in (0, 3) else W_PLAIN)
    for c in LEVERS.values():
        set_tile(*c, G_LEVER_OFF)
    BLOCKED.clear()
    for y in range(1, 28):
        for x in range(1, 28):
            t = m.tiles[tile_index(m, x, y)]
            if t > 100 and (x, y) not in RING_A + RING_B:
                BLOCKED.add((x, y))
    BLOCKED.update(RING_A[1:] + RING_B[1:3] + [MONITOR])
    tiles = lightning_tiles()
    for t, (g, lever, purple, entry) in tiles.items():
        set_tile(*t, 0 if purple else (G_LIGHTNING if entry else G_LIGHTNING_BLOCK))

    chains = [ring_chain(SWITCH_A, RING_A, V_A0, V_A1, False), ring_chain(SWITCH_B, RING_B, V_B0, V_B1, True),
              monitor_chain(), map_monitors_chain(), portal3_chain()]
    assert len(heads) + len(chains) + 1 == LEVER_CHAINS[1]
    chains += [lever_chain(n, tiles) for n in sorted(LEVERS)]
    chains += [lightning_chain(t, lever, purple, entry) for t, (g, lever, purple, entry) in sorted(tiles.items())
               if entry]
    chains.append(podest_chain())
    assert len(heads) + len(chains) == PODEST_CHAIN
    assert len(heads) + 3 == MONITOR_CHAIN
    for c in chains:
        es = c.build(len(events))
        heads.append(len(events))
        automap.append(c.automap)
        events += es
        for x, y in c.tiles:
            m.tiles[tile_index(m, x, y) + 1] = len(heads)
    for (x, y), ci in kept_tiles.items():
        m.tiles[tile_index(m, x, y) + 1] = ci
    assert len(heads) < 255, len(heads)
    m.heads, m.events, m.automap = heads, events, bytearray(automap)
    return mm.serialize(m)


# ------------------------------------------------------------------ initial savegame: automap of 485 explored
def build_automap(src):
    """Sets all exploration bits of the automap of map 485 in the unpacked Save.00/Automap.amb."""
    path = bp.sub(src, MAP)
    data = open(path, 'rb').read()
    assert len(data) == (27 * 27 + 7) // 8, len(data)
    open(path, 'wb').write(b'\xff' * len(data))


# ------------------------------------------------------------------ graphics
MONITOR_PNG = os.path.join(HERE, '..', 'screen_temple_map.png')     # 32x24 RGBA in palette 55, colour 0 transparent
PODEST_SUNK_PNG = os.path.join(HERE, '..', 'temple_podest_sunk.png')    # 32x32, same palette
PODEST_TOP_PNG = os.path.join(HERE, '..', 'temple_podest_top.png')  # 32x32, same palette (vault top 312 with four slots)


def palette55():
    return [tuple(c[:3]) for c in tx.decode_palette(amb.read_container(os.path.join(DATA, 'Palettes.amb'))[55])[:16]]


def placeholder_overlay_rows():
    """Copy of the empty screen (overlay 122) with three concentric squares and the centre in colour 3 on 6."""
    ovl = amb.read_container(os.path.join(DATA, '2Overlay3D.amb'))
    rows = tx.decode_texture(ovl[122], 32, 24)
    screen = [(x, y) for y in range(24) for x in range(32) if rows[y][x] == 0]
    x0, x1 = min(p[0] for p in screen), max(p[0] for p in screen)
    y0, y1 = min(p[1] for p in screen), max(p[1] for p in screen)
    for x, y in screen:
        rows[y][x] = 6
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for r in (cy - y0 - 1, cy - y0 - 4, cy - y0 - 7):
        for k in range(-r, r + 1):
            for px, py in ((cx + k, cy - r), (cx + k, cy + r), (cx - r, cy + k), (cx + r, cy + k)):
                rows[py][px] = 3
    rows[cy][cx] = 3
    return rows


def write_monitor_png(rows):
    pal = palette55()
    raw = bytearray()
    for row in rows:
        raw += b'\0' + b''.join(bytes(pal[v]) + (b'\0' if v == 0 else b'\xff') for v in row)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 32, 24, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b'')
    open(MONITOR_PNG, 'wb').write(png)


def texture_from_png(path, width, height):
    """Texture from a PNG that Robert edits by hand. Colours must be the 16 colours of palette 55 (colour 3 and 12 are
    the same, 3 is used), transparent pixels become colour 0."""
    w, h, px = tx.read_png(path, alpha=True)
    assert (w, h) == (width, height), (path, w, h)
    pal = palette55()
    index = {}
    for i in range(15, 0, -1):          # lower index wins for equal colours (3 before 12)
        index[pal[i]] = i
    rows = []
    for y, line in enumerate(px):
        row = []
        for x, (r, g, b, a) in enumerate(line):
            if a < 128:
                row.append(0)
                continue
            assert (r, g, b) in index, '%s: pixel (%d,%d) colour %02x%02x%02x is not in palette 55' % (
                os.path.basename(path), x, y, r, g, b)
            row.append(index[(r, g, b)])
        rows.append(row)
    return tx.encode_texture(rows, width)


def monitor_overlay():
    """Overlay 159 from screen_temple_map.png. Without the PNG the placeholder is written as PNG first."""
    if not os.path.exists(MONITOR_PNG):
        write_monitor_png(placeholder_overlay_rows())
    return texture_from_png(MONITOR_PNG, 32, 24)


def build_labdata(raw):
    lab = ld.parse(raw)
    lab.objects = lab.objects[:BASE_OBJECTS]
    lab.object_groups = lab.object_groups[:BASE_GROUPS]
    lab.walls = lab.walls[:BASE_WALLS]
    objs = []
    for o in (OBJ_LIGHTNING_WALK, OBJ_LIGHTNING_BLOCK, OBJ_LEVER_OFF, OBJ_LEVER_ON, OBJ_LAMP, OBJ_PODEST_TOP,
              OBJ_PODEST, OBJ_PODEST_BASE, OBJ_PODEST_SUNK):
        lab.objects.append(bytearray(o))
        objs.append(len(lab.objects))

    def group(entries, automap=0):
        g = bytearray(66)
        g[0:2] = struct.pack('>H', automap)          # automap type of the group (5 = trap, like group 30 of labdata 19)
        for k, (x, y, z, o) in enumerate(entries):
            g[2 + k * 8:10 + k * 8] = struct.pack('>HHHH', x, y, z, o)
        return g
    lab.object_groups.append(group([(x, y, z, objs[0]) for x, y, z in LIGHTNING_SPOTS], 5))
    lab.object_groups.append(group([(x, y, z, objs[1]) for x, y, z in LIGHTNING_SPOTS], 5))
    lab.object_groups.append(group([(255, 255, 0, objs[2])]))
    lab.object_groups.append(group([(255, 255, 0, objs[3])]))
    assert len(lab.object_groups) == G_LEVER_ON
    lab.object_groups.append(group([(255, 255, LAMP_Z, objs[4])]))
    assert len(lab.object_groups) == G_LAMP
    lab.object_groups.append(group([(255, 255, PODEST_HEIGHT, objs[5]), (255, 255, 0, objs[6]), (255, 255, 0, objs[7])]))
    assert len(lab.object_groups) == G_PODEST
    lab.object_groups.append(group([(255, 255, 0, objs[8])]))
    assert len(lab.object_groups) == G_PODEST_SUNK
    header, ovs = lab.walls[116 - 100 - 1]           # wall 116: screen like the other building screens
    ovs = [bytearray(o) for o in ovs]
    ovs[0][1] = OVL_MONITOR_MAP
    lab.walls.append((bytearray(header), ovs))
    assert len(lab.walls) == W_MONITOR_MAP - 100
    header = lab.walls[104 - 100 - 1][0]             # wall 104: switch of the desert city
    for i in range(len(RING_SWITCH)):
        lab.walls.append((bytearray(header), [bytearray([1, OVL_RING_SWITCH + i, 48, 26, 32, 22])]))    # 1 = colour 0 is transparent
    assert len(lab.walls) == W_RING_SWITCH + len(RING_SWITCH) - 101
    return ld.serialize(lab)


def write_texts():
    for lang, root in ((0, os.path.join(DATA, 'AllTexts')), (1, EN_TEXTS)):
        d = os.path.join(root, '2Map_texts.amb', str(MAP))
        existing = sorted(os.listdir(d))
        assert len(existing) >= 3, existing
        for n, t in TEXTS.items():
            with open(os.path.join(d, '%03d.txt' % n), 'w', encoding='utf-8-sig', newline='') as f:
                f.write(t[lang])


# ------------------------------------------------------------------ map 484 (ancient building, same labdata)
LAMP_MAP = 484
LAMPS_484 = [(5, 17), (5, 25), (11, 17), (9, 3), (10, 6), (11, 8), (12, 12), (5, 10), (7, 11), (5, 13), (12, 4),
             (21, 11), (18, 12), (24, 12), (24, 4), (16, 4), (16, 8), (26, 9), (20, 23), (17, 18), (17, 24),
             (20, 25), (25, 25), (25, 21), (25, 17), (23, 19), (20, 19), (9, 23), (13, 22), (13, 24), (13, 26),
             (13, 20), (11, 20), (11, 26)]


def build_lamps_484(raw):
    """Ceiling lamps on free floor tiles of map 484. (16,4) is a wall gate (DynTile, var 421): its open state shows
    the lamp too."""
    m = mm.parse(raw)
    assert m.w == 28 and m.h == 28 and m.header[6] == LAB
    for x, y in LAMPS_484:
        i = ((y - 1) * m.w + x - 1) * 2
        assert m.tiles[i] in (0, G_LAMP), (x, y, m.tiles[i])
        m.tiles[i] = G_LAMP
    gates = 0
    for e in m.events:
        if e[0] == 0x1e and (e[1], e[2]) in LAMPS_484 and struct.unpack('>H', e[8:10])[0] in (0, LAMP_MAP):
            tiles = int.from_bytes(e[5:8], 'big')
            off, on = tiles >> 12, tiles & 0xfff
            assert (e[1], e[2]) == (16, 4) and off in (0, G_LAMP) and on == W_PLAIN, (e[1], e[2], off, on)
            e[5:8] = ((G_LAMP << 12) | on).to_bytes(3, 'big')
            gates += 1
    assert gates == 1
    return mm.serialize(m)


# ------------------------------------------------------------------ map 483 (city surface): stairs into 484
CITY_MAP = 483
STAIRS_483 = {(8, 10): (8, 9), (8, 30): (8, 22)}        # north-west and south-west building, looking south like (32,10)
CITY_CHAINS = 27                                        # chains before the two stairs were added


def build_stairs_483(raw):
    """Teleports on the stairs of the western buildings, copies of chain 13 (stairs (32,10) of the north-east one)."""
    m = mm.parse(raw)
    if len(m.heads) > CITY_CHAINS:                      # already done
        assert len(m.heads) == CITY_CHAINS + len(STAIRS_483)
        return raw
    template = m.events[m.heads[12]]
    assert template.hex() == '01150902ff0001e400ffffff'
    for (x, y), (tx_, ty) in STAIRS_483.items():
        i = tile_index(m, x, y)
        assert m.tiles[i] == 104 and m.tiles[i + 1] == 0, (x, y)
        e = bytearray(template)
        e[1], e[2] = tx_, ty
        m.heads.append(len(m.events))
        m.events.append(e)
        m.automap.append(m.automap[12])
        m.tiles[i + 1] = len(m.heads)
    return mm.serialize(m)


def main():
    os.makedirs(bp.WORK, exist_ok=True)
    maps = bp.unpack('2Map_data.amb', 'AMPC')
    raw = open(bp.sub(maps, MAP), 'rb').read()
    open(bp.sub(maps, MAP), 'wb').write(build_map(raw))
    raw = open(bp.sub(maps, LAMP_MAP), 'rb').read()
    open(bp.sub(maps, LAMP_MAP), 'wb').write(build_lamps_484(raw))
    raw = open(bp.sub(maps, CITY_MAP), 'rb').read()
    open(bp.sub(maps, CITY_MAP), 'wb').write(build_stairs_483(raw))
    bp.pack('2Map_data.amb', 'AMPC', maps)

    automaps = bp.unpack('Save.00/Automap.amb', 'AMBR')
    build_automap(automaps)
    bp.pack('Save.00/Automap.amb', 'AMBR', automaps)

    lab_raw = build_labdata(amb.read_container(os.path.join(DATA, '2Lab_data.amb'))[LAB])
    for rel in ('2Lab_data.amb', '3Lab_data.amb'):          # 2Lab_data and 3Lab_data must stay identical
        labs = bp.unpack(rel, 'AMPC')
        open(bp.sub(labs, LAB), 'wb').write(lab_raw)
        bp.pack(rel, 'AMPC', labs)

    objects3 = amb.read_container(os.path.join(DATA, '3Object3D.amb'))
    files = {i: objects3[i] for i in (LIGHTNING_TEX, LAMP_TEX, PODEST_BASE_TEX)}
    files[PODEST_TOP_TEX] = texture_from_png(PODEST_TOP_PNG, 32, 32)
    files[PODEST_SUNK_TEX] = texture_from_png(PODEST_SUNK_PNG, 32, 32)
    bp.amnp_set('2Object3D.amb', files)
    overlays = {OVL_MONITOR_MAP: monitor_overlay()}
    for i, name in enumerate(RING_SWITCH):
        overlays[OVL_RING_SWITCH + i] = texture_from_png(os.path.join(HERE, '..', 'temple_ring_switch_%s.png' % name), 32, 22)
    bp.amnp_set('2Overlay3D.amb', overlays)

    write_texts()
    bp.run('AmbermoonTextManager', '-i', DATA, os.path.join(DATA, 'AllTexts'), '-f', '2Map_texts.amb')
    print('built map', MAP)


if __name__ == '__main__':
    main()
