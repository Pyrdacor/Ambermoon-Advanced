"""Writes the ReadMe of the WHDLoad package: the ReadMe of the install of Harry/Wepl (V2.3) with the supported versions
and the history of the unofficial versions 2.4 and 2.5 (see ambermoon.asm).

    python readme.py SOURCE TARGET
"""
import sys

VERSIONS_AFTER = '- German/English 1.16 from https://github.com/Pyrdacor/Ambermoon/\n'
VERSIONS = '''\
- 1.22 from https://github.com/Pyrdacor/Ambermoon/ (czech, english, french,
  german, polish, spanish)
- Ambermoon Advanced from https://github.com/Pyrdacor/Ambermoon-Advanced/
  (english, german)
'''

HISTORY_AFTER = '- increased chip-memory from 512K to 576K (issue #5987)\n'
HISTORY = '''\
V2.4 (30-11-2026, unofficial, not by Harry/Wepl, made for
  https://github.com/Pyrdacor/Ambermoon/ from the source of V2.3)
- added support for Ambermoon 1.22 in all languages (czech, english,
  french, german, polish, spanish): the same patches as for 1.17 (interrupt
  acknowledge, vbr, IOCACHE buffers) at the new offsets
- intro and extro patches for the french, czech, polish and spanish
  versions (vbr, interrupt acknowledge, restoring the system after the intro,
  rmb wait of the extro)
V2.5 (19-12-2026, unofficial, not by Harry/Wepl)
- added support for Ambermoon Advanced: the patches of its fantasy intro
  (the version before the fix for the 68060: interrupt acknowledge), the
  patches of its AM2_CPU (vbr, IOCACHE buffers) are searched by
  whdload/patches.py of https://github.com/Pyrdacor/Ambermoon-Advanced/
  when the slave is built
- this package is installed already: the files of the game are in "data"
- WHDLoad writes the saved games to the disk when the game is left (write
  cache): leave it with "Quit" in the options or the quit key (F10), not with
  a reset or by switching the computer off
'''


def main():
    text = open(sys.argv[1], encoding='latin-1').read()
    for after, add in ((VERSIONS_AFTER, VERSIONS), (HISTORY_AFTER, HISTORY)):
        if text.count(after) != 1:
            raise SystemExit('%s: "%s" not found once' % (sys.argv[1], after.strip()))
        text = text.replace(after, after + add)
    open(sys.argv[2], 'w', encoding='latin-1', newline='\n').write(text)


if __name__ == '__main__':
    main()
