# WHDLoad

The WHDLoad slave and the WHDLoad packages of Ambermoon Advanced. The workflow `.github/workflows/whdload.yml` builds
them for the newest release in `releases/` on every push to main that changes a release archive or this folder, and
attaches the packages to a draft release "Ambermoon Advanced X.XX (WHDLoad)" (tag `whdload-vX.XX`), which is published
by hand. By hand: Actions -> whdload -> Run workflow, with a version.

- `ambermoon.asm`: the slave, version 2.5 (unofficial), based on 2.3 of Harry/Wepl (whdload.de, public domain). It
  supports Ambermoon 1.05 to 1.22 and Ambermoon Advanced: its fantasy intro is the one before the fix for the 68060
  and has its own patches. The slave knows the programs by the sum of the sizes of their hunks and the loader by the
  CRC16 of its first 300 bytes.
- `patches.py`: every version of Ambermoon Advanced has another AM2_CPU. The script finds its two patch points (vbr,
  the size of the buffers of the filesystem handler) by their bytes and writes `patches_table.i` and
  `patches_lists.i`, which the slave includes. It fails if the slave does not know the loader or another program of
  the release: then the slave needs new patches by hand.
- `readme.py`: the ReadMe of the package (the one of Harry/Wepl with the versions and history of 2.4 and 2.5).
- `build.sh slave SLAVE RELEASE...` and `build.sh package SLAVE DRAWER ARCHIVE RELEASE`: the slave of the given
  extracted releases and an installed package of a release. Used by `advanced.sh` and by the workflow `whdload` of
  [Pyrdacor/Ambermoon](https://github.com/Pyrdacor/Ambermoon), which checks out this folder: one slave for both
  games. The details are in the script.
- `advanced.sh slave|package|all X.XX [OUT]`: the slave (`OUT/slave`) and the packages
  `OUT/Ambermoon-Advanced-X_XX-<Language>-WHDLoad.lha` of a version of Ambermoon Advanced (OUT: `releases/whdload`,
  ignored by git).

The package is installed already: the drawer `AmbermoonAdvanced` (`Ambermoon` for Ambermoon, copy it to the hard disk)
with the slave, the icons and documents of the install of Harry/Wepl, the source of the slave (`src`) and the release
(`data`). It needs WHDLoad 18 or newer and a Kickstart 1.3 image for the Kickstart emulation
(`Devs:Kickstarts/kick34005.A500` and `kick34005.A500.RTB`).

WHDLoad writes the saved games to the disk when the game is left (write cache, see the option `NoWriteCache`): leave
the game with "Quit" in the options or with the quit key F10, not with a reset.

Tested in FS-UAE (A1200, Kickstart 3.1, WHDLoad 20.1) with the german version 1.33: fantasy intro, intro, new game,
saving, quitting, and continuing the saved game after a new start.
