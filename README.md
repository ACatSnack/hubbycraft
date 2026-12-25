# Minecraft Modpack - sync manifest

Minecraft 1.21.1, NeoForge 21.1.268. This repo holds only a small manifest (mod download links,
hashes and shared config), built with [packwiz](https://packwiz.infra.link/). The mod jars are
downloaded from Modrinth/CurseForge when the game starts.

## One-time setup (player)

1. Close the game. In Prism, open the instance folder (Folder button), then the `minecraft` folder.
2. **Back it up first:** copy the whole instance (right click the instance, Copy), or at least
   rename `mods` to `mods.old`.
3. Delete the `mods` folder (it is recreated on the first launch, about 1 GB downloaded once).
   Do not delete `saves`, `options.txt` or your Xaero data.
4. Download `packwiz-installer-bootstrap.jar` from
   <https://github.com/packwiz/packwiz-installer-bootstrap/releases> and put it in that `minecraft` folder.
5. Instance settings > Custom commands > tick "Custom commands", and set **Pre-launch command** to:

   ```
   "$INST_JAVA" -jar packwiz-installer-bootstrap.jar https://raw.githubusercontent.com/ACatSnack/hubbycraft/main/pack.toml
   ```

6. Launch. The first start is slow while it downloads; later starts take a few seconds and only
   fetch what changed.

If a launch prints a CurseForge "manual download" prompt for a mod, download that file in the browser
as shown and put it in the folder it names; this only happens for CurseForge-only mods.

## Updating (host)

Close the game, then from this folder:

```
./sync.sh "what changed and why" push
```

Skipping `push` only commits locally. Your friend gets the change on their next launch.

## Notes

- Personal configs (Xaero, JEI, Inventory Profiles Next, Jade, e4mc) are copied once and then never
  overwritten, so each player keeps their own settings.
- Packwiz only deletes mods it installed itself, which is why the one-time `mods` cleanup matters.
- Worlds are never synced; the world lives on the host's PC and is shared through e4mc.
