---
name: bg3-ingame-photos
description: >-
  Take real in-game photos of a Baldur's Gate 3 outfit from this repository, semi-automatically: a model in
  the outfit on a fixed camp spot, Photo Mode opened and its camera placed by Script Extender Lua, eight
  views captured round her, cropped to 1920 x 1080 gallery views and a four-panel turnaround. Covers the
  shoot spot and the two models (Shadowheart for Body Type 1, Echo Karlach for Body Type 3), taking control
  of a companion, facing her, the orbit for each body, simulated cloth, leaving Photo Mode, cropping, the
  gamma lift, stripping metadata and where the pictures go (mod.io and Nexus galleries, Patreon and Ko-fi
  posts). Use it whenever the user asks for in-game shots, screenshots, a turnaround, gallery or promo
  pictures of an outfit worn in game, or to replace generated pictures with real ones, even if they don't
  name Photo Mode.
---

# In-game outfit photos

Players read generated pictures as false advertising (Nexus comments, 2026-12-05). The gallery shows the outfit
as it really is in game, taken the same way for every mod so the pages match. The user does not take screenshots by
hand: this skill drives the running game. A Blender render is never offered for a picture with a face (the faces
looked wrong); that is the `bg3-character-render` skill, kept for other jobs.

Worked examples, all 2026-12-06: Derethee (first test), Aerobics, Y2K Street, Sock Hop, Hello Owlie, Mosh Pit and
Dragon Officer, the last two on both models. The pictures are in `projects/<outfit>/publishing/ingame-<date>/`;
the method's history is the handbook entry "In-game outfit photos from a script".

## What is made

- Eight views round her at 45° steps, captured at the game window's full size (3840 x 2160 on the user's screen).
- `tools/ingame_photo/crop.py` turns them into `<prefix>-<angle>.jpg`, 1920 x 1080, she fills about 90% of the
  height, and `<prefix>-turnaround.jpg`: front, side, back, other side in four 480 x 1080 panels.
- A midtone lift, gamma 0.85, is on by default: the user found the raw camp shots dark [agreed].
- Prefix: `<outfit>-bt1` and `<outfit>-bt3` when there are two bodies.
- The format the user liked (2026-12-06): the four-panel turnaround plus tight 16:9 single views.

## Before a run

- The game is running with Script Extender, in a camp save, and the bg3-data MCP is connected (`bg3_se_status`).
- **The user keeps hands off during a run.** A capture while they type grabs the wrong window.
- The spot and the models are in `tools/ingame_photo/spots.json`: the Act 1 camp clearing (no bushes in the orbit),
  its position, yaw −110.8 and the orbit for each body. Use it for every outfit, so the backgrounds match.
  - Body Type 1: **Shadowheart** (the default model; the user, 2026-12-06).
  - Body Type 3: **Echo Karlach** (a hireling in the user's party, Tiefling_Zariel, BodyShape 1).
  - Body Type 2: **Echo Astarion** (a hireling; uuid in `spots.json`), at Karlach's orbit, 2.7 / 1.05 / 0.95: at
    2.4 m his hair touched the top of the crop band [measured, Hello Owlie 2026-12-08]. To face him, the temporary
    item goes at the spot minus 4 × (sin yaw, 0, cos yaw); plus turned him to yaw −110.8. Minus was right for Echo
    Minthara (Body Type 1) and Echo Wyll (Body Type 2) as well (Harlequin, 2026-12-10), so try minus first on a new
    model.
  - Another body only when an outfit needs one; add it to `models` with its own orbit.
  - **The user's own character**, when the user picks her by having her selected and dressed in game: she is the
    `ClientControl` entity in the client context; check the outfit with `Osi.GetEquippedItem` and that
    `ArmorSetState.State` is "Vanity". Facing by the minus rule worked for a hireling too (Varanna, Harlequin
    2026-12-11). Return her afterwards: teleport back and steer at a second temporary item.
- **One model in camp at a time.** A party member who is not controlled walks back to their own camp spot after a
  teleport and turns up in the set (stacked on the model, or the model moved off the spot). Ask the user to bring one
  model to camp at a time, or dismiss the other to their camp place first. If both must stay, teleport the other away
  just before opening Photo Mode (it pauses the world) and check all eight raw captures for people before cropping
  (Hello Owlie reshoot, four tries; handbook 2026-12-11, "Two models in one camp").

## The run

**She faces the sun, so the front camera looks away from it** (the user, 2026-12-10: "make sure the camera is
facing away from the sun"). Until then the model stood at yaw 69.2 with the sun behind her; her front was in shade,
which is why the earlier sets looked dark and needed the gamma lift. On a new spot or at another time of day, take one
front capture first and check her front is lit before the orbit.

1. **Take control of the model**: click her portrait with `bg3_click ... shot=False` (Shadowheart at 50,620,
   Karlach at 50,730 on the user's screen). A companion who isn't controlled walks off to her own camp place, even
   after a teleport. `Osi.MakePlayerActive(uuid)` from the server context takes control without a click (used for
   the Harlequin shoot, 2026-12-10).
2. **Put her on the spot**: `Osi.TeleportToPosition` to the spot's position.
3. **Face her the same way**: create a temporary item 4 m in front of the spot (`Osi.CreateAt(Osi.GetTemplate(<any
   outfit item>), x, y, z, 1, 0, "")`, at home + front x 4), `Osi.SteerTo(model, item, 1)`, check her client
   Transform reads yaw −110.8, then `Osi.RequestDelete(item)`. What fails: steering at another companion (she
   wanders off) and writing `Steering.TargetRotation` (it turns only the server's copy).
4. **Equip the outfit before Photo Mode.** Photo Mode pauses the world: a change made while it is open shows only
   after leaving it. To move items from one model to another: `Osi.Unequip`, `Osi.ToInventory`, then `Osi.Equip`.
5. **Simulated cloth starts collapsed** and springs out only once she moves. Walk her 1.5 m back and return
   (`Osi.CharacterMoveToPosition`, "Walk", about 4 s each way), so she ends on the spot facing the same way; check
   one capture before the run (Sock Hop's hand sank into the skirt without this).
6. **Open Photo Mode and install the camera controller**: send `tools/ingame_photo/controller.lua` with
   `bg3_se_eval(context="client")`. It opens Photo Mode through the HUD's view model and installs a Tick handler
   that places the Photo Mode camera from `Script Extender\bg3photo\cmd.txt` and acknowledges each placement.
   - With the controller layout on (LT/RB prompts) the HotBar widget is gone: open Photo Mode through any widget whose
     DataContext has `TogglePhotoModeOnCommand` (HudIndicator works); the Photo Mode widget is then `PhotoMode_c`.
   - The controller can also be sent as a file: copy `controller.lua` into the Script Extender IO folder
     (`bg3photo\`) and run `load(Ext.IO.LoadFile("bg3photo/controller.lua"))()`.
7. **Hide the Photo Mode panel**: read `PhotoPreviewOn` on the Photo Mode widget's DataContext and want it true.
   P toggles it, and the setting carries over between sessions, so never press P blindly (the panel burned "Take
   Photo" into a set once). The first key press after the controller layout only switches the UI back: read it
   again after every P.
8. **Run the orbit** from PowerShell (it needs no MCP: only one process can hold the SE console):

   ```powershell
   tools/ingame_photo/orbit.ps1 -Prefix <capture dir>\o -Uuid <model uuid> -Dist 2.4 -CamH 1.0 -TgtH 0.9
   ```

   Take `-Dist`, `-CamH` and `-TgtH` from `spots.json`: 2.4 / 1.0 / 0.9 for Body Type 1, 2.7 / 1.05 / 0.95 for
   Karlach (at 2.4 m her horns touched the top of the frame) [measured]. It saves `o_000.png` ... `o_315.png`.
   `bg3_screenshot` is not used: it isn't DPI-aware and caught only a quarter of the scaled 4K screen.
9. **Crop, then strip**:

   ```powershell
   python tools/ingame_photo/crop.py <capture dir> projects/<outfit>/publishing/ingame-<date> <prefix>
   python outfit.py strip-metadata projects/<outfit>/publishing/ingame-<date>
   ```

   Look at every view before showing it: a bush, the panel or a sunk hand means a reshoot. With the sun on her front
   the gamma lift is barely needed; keep a no-lift copy (`no-lift/`) for the user to compare.
10. **A face close-up for likeness** costs nothing while Photo Mode is open, when a cover will be painted from the
    shoot: `orbit.ps1 -Angles 0,315 -Dist 0.75 -CamH 1.6 -TgtH 1.58` on Body Type 1. One paint pass with the 315 view as
    the pose, the front view for the outfit and the face close-up kept her hair colour, eyes, liner and jewellery
    (Harlequin 2026-12-11; the cover brief's method is in the outfit skill's `references/release.md`). Where it fell
    short, say in the brief: "smooth, sleek" for slicked hair, and where the boot top sits (handbook 2026-12-11, "A new
    cover from the user's own character").

**A weapon in the shot.** The user ticks Photo Mode's "Show weapons" by hand: setting `ShowWeapons` from Lua changes
the value and not the game. A sheathed staff stands above the head and the fixed crop band cuts it in the back views:
`crop.py --band 20,2160` keeps it. Raw captures and face close-ups go to the ignored
`reference/game/<outfit>/ingame-<date>/`, never to a tracked folder (Tangerine Tide, 2026-12-14).

## Leaving the game as you found it

The controller left installed made the game look frozen to the user. After every run:
1. `PHOTO.stop()` in the client context.
2. Press P until `PhotoPreviewOn` reads false (it sometimes needs two presses), so the panel shows.
3. Click the panel's close button: `bg3_click` 1890,28 `shot=False`. Neither Esc (it opens the game menu) nor the
   HUD's toggle command leaves Photo Mode.
4. Check the HotBar widget is Visible and no Photo Mode camera is left.

## Where the pictures go

Each upload is outward-facing: the user's word first, per page.
- **mod.io gallery**: the turnaround(s) after the items picture and any character pictures; on a page with a
  generated T-pose, they replace it. Upload route: `bg3-mod-publish` `references/modio.md` (`POST /media` with a
  zip named `images.zip`).
- **The Outfit Pack** (mod.io and Nexus): each outfit's items picture followed by its turnaround(s). Leave other
  users' Nexus images alone. Nexus route: `bg3-mod-publish` `references/browser-fallback.md` ("Reordering").
- **Patreon and Ko-fi release posts**: the turnaround in the text, Body Type 1 first, both bodies when there are two
  (`bg3-mod-publish` `references/patreon.md`, `references/kofi.md`).
- No note on any page about the change; the pictures are added quietly (the user, 2026-12-05).
- Record each gallery change in `docs/validation.md` and the outfit's `publishing/modio-listing.md`.

## Open

- The mod.io covers (thumbnails) are still painted art, though a cover can be painted from a shoot (step 10); the user
  hasn't asked for in-game covers.
- A `bg3_photo` MCP tool could run steps 6-9 in one call; not built.
- When the bg3-data connector will not start (its `layers.json` named a Divine.exe that no longer existed, and that
  value outranks `BG3_DIVINE`), a script can import the connector's own `bg3data.se` and `bg3data.gameui` with
  `sources.CONFIG` pointed at a temporary copy of the file (`uv run --directory C:\src\bg3-data-mcp python <script>`).
  The path in `layers.json` is the user's to fix.
- A camp companion can stand in the background of the 90-degree view (by the boat): check that view before cropping.
