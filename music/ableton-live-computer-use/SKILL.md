---
name: ableton-live-computer-use
description: Drive Ableton Live 12 by screen control when the ableton-mcp API cannot, such as bounce, Collect All, Settings (audio device, buffer), plug-in GUI edits, consolidate, dialogs, and Live manual lookup. Use for "click in Ableton", "change the buffer size", or a requested UI fallback. Do NOT use for jobs the server covers (export_audio, save_set_as, input routing, Arrangement MIDI note read-back, freeze, warp markers, tracks, clips, tempo, device parameters) unless the UI is explicitly requested or the tool fails/is unavailable. Do NOT use for Cortex Control or TotalMix work (quad-cortex-neural-capture), or transcribing audio (transcribe-guitar-riff).
---

# Ableton Live via screen control

Do in Live's UI what the API cannot, and know the program well enough to
do it right the first time. The manual is one command away; the screen is
the source of truth for state; the API is the source of truth for numbers.

Rig: Live 12.4.5 Suite on macOS, two displays, `ableton-mcp` control
surface installed, Neural DSP and Odeholm plug-ins in use.

## Host-environment translation

| Abstract action | Claude Code (this host) | Cowork / desktop bridge |
| --- | --- | --- |
| Ask for app control | `mcp__computer-use__request_access` with apps `["Ableton Live 12 Suite"]` (bundle `com.ableton.live`) | `computer_resolve_access` then `computer_request_access` |
| Look | `mcp__computer-use__screenshot`, then `zoom` on the region you will act on | `computer_screenshot` (scale 0.6 to orient, 1.0 to aim), `computer_zoom` |
| Pick the display | `mcp__computer-use__switch_display` with the name from the screenshot note | `computer_switch_display` |
| Bring Live forward | `mcp__computer-use__open_application` | `computer_open_application` |
| Click, drag, type, keys | `left_click`, `double_click`, `right_click`, `left_click_drag`, `type`, `key`, `scroll`; `computer_batch` for predictable sequences | `computer_left_click`, `computer_left_click_drag`, `computer_type`, `computer_key` |
| Where did the click land | `mcp__computer-use__cursor_position` | `computer_cursor_position` |
| Read or write Live state exactly | `get_session_info`, `get_track_info`, `get_device_parameters`, `get_arrangement_info`, `set_*`, `load_*` | ableton-mcp equivalents, or ask the user to read the value |
| Query the manual | `python3 scripts/live_manual.py search "..."` (Bash) | same script; needs Python 3.9+ and network once |
| Check files and logs | Bash: `ls -la`, `tail ~/Library/Preferences/Ableton/Live\ 12.4.5/Log.txt` | `device_bash` |

Paths are relative to this skill's directory (`${CLAUDE_SKILL_DIR}` or
`$SQUAD_SKILL_DIR`). The manual script is standard-library Python; the
first query downloads the 42 chapters into
`~/.cache/ableton-live-manual/12/` and every later query is offline.

## Objective and guardrails

Done means: the requested change is visible on screen or in a file, has
been verified by a second channel (API read, file time, Status Bar, or a
zoomed screenshot taken after the action), and the report says exactly
what was changed, what was left alone, and what could not be verified.

- **API before pixels.** If `ableton-mcp` has a function for it, use the
  function and verify with a screenshot. Screen control is for the rest:
  see "Where the API stops" in `references/how-live-works.md`.
- **Keys before clicks.** Every menu command has a shortcut or a menu-bar
  path; both are layout-independent. Click only when no key reaches the
  control. `references/keyboard-shortcuts.md` is verified against the
  manual's tables.
- **One change, one screenshot.** Re-screenshot before every click at a
  new position: the user works in the same window and it moves.
- **Undo covers edits, not I/O.** Cmd+Z reverts clip, note, device, and
  mixer edits. It does not revert Save, Save As, Collect, Export, Bounce
  files on disk, plug-in rescans, Options.txt, or audio-device changes.
  Those wait for the user's yes unless the request names them.
- **Never** quit Live, close the Set, press Arrangement Record (F9) or
  Session Record, arm tracks, delete tracks or clips, change the audio
  device or buffer, or answer a dialog's question, unless the request
  says so. Live's dialogs ("Save changes?", missing files, "Set was not
  closed properly") are the user's to answer: quote them and stop.
- **Before anything records in a shared set, list every armed track.**
  Band sets get saved with someone else's track armed, and that track
  records alongside yours (noise on the main lane plus an extra take
  lane). `get_track_info` reports arm for each track; read them all and
  have the user disarm or confirm every one. Exclusive Arm only acts on
  the next arm click; it does not disarm what is already armed.
- **Edit a shared set as a copy.** Save Live Set As... a new `.als` name in
  the same Project first, so the original stays identical to the shared
  copy, then compare with `scripts/als_diff.py` (recipe in
  `references/task-recipes.md`).
- **Stop and ask** when: a plug-in GUI or dialog you do not recognize is
  in front; a click landed somewhere other than aimed twice in a row (see
  the click-offset section of `references/screen-control-playbook.md`); the
  Set name in the title bar is not the one the user named; the transport
  is recording; or a step would write outside the Project folder.
- **Report what the screen showed**, not what you intended. A shortcut
  that produced no visible change is a finding, not a success.

## Step-by-step

### 1. Route the task

Split the request into API steps and screen steps. Anything in the
ableton-mcp tool list (tracks, clips, notes, tempo, volume, pan, device
parameters, browser loads, playback, cue points, arrangement loop) is an
API step. So are `export_audio`, `save_set`, `save_set_as`,
`get_track_routing_options`, `set_track_input`, `set_track_monitoring`,
`set_track_arm`, `set_track_solo`, `set_track_mute`,
`get_arrangement_clip_notes`, `freeze_tracks`, `unfreeze_tracks`, warp-marker
tools, `split_arrangement_clip`, `comp_take_lane_region`, and
`set_track_automation`; see their limits in "Where the API stops".
Settings, output-routing changes, Collect All, plug-in GUI edits,
Consolidate, bounce, interactive comp auditioning, mapping, dialogs, and
browser operations the tools cannot resolve are screen steps. Keep UI
recipes as fallbacks when a tool is unavailable, fails, or the user asks
for the UI. If the whole task is
API-shaped, this skill is not needed; do it with the API and finish.

### 2. Read the manual before an unfamiliar UI step

```bash
python3 scripts/live_manual.py search "render as loop"      # ranked hits with section number, URL, snippet
python3 scripts/live_manual.py show 5.1.3 --deep            # a section and its subsections
python3 scripts/live_manual.py shortcuts "locator"          # shortcut rows, Mac keys
python3 scripts/live_manual.py toc arrangement-view         # a chapter's outline
```

Search is AND-of-terms with title bonus; it falls back to partial
matches and exits 1 with "no results" when nothing matches. `show`
accepts a number (`6.13`), an anchor id (`consolidating-clips`), or a
title. Cite the section number in the report when the manual decided a
step. `references/how-live-works.md` is the short model; the manual is the
long one.

### 3. Get in and orient

1. Request access (table above). Read which display Live is on; switch
   to it. `open_application` if Live is not frontmost.
2. Screenshot. Record: Set name, view (Session or Arrangement), Play and
   Record state, any open dialog or plug-in window, browser visible or
   not, Clip/Device View showing. `references/ui-map.md` names every
   region of the window and the nine Control Bar groups.
3. Calibrate the click offset once: click a harmless unique-height
   target and compare `cursor_position` with the aim. If offset, aim
   `y + offset` all session and lean harder on keys.
4. Stop the transport (Space, or the Stop button) unless the task needs
   playback.

### 4. Act, keyboard-first

For each screen step, follow the matching recipe in
`references/task-recipes.md` (export, Save As, Collect All, Settings,
plug-in windows, freeze and bounce, consolidate, warp, locators, groups,
mapping, missing files). The generic loop:

1. Put focus where the command applies (Option+1 Session, Option+2
   Arrangement, Option+3 Clip View, Option+4 Device View, Option+5
   Browser; or click the target's title bar).
2. Issue the command by shortcut or menu path. Type values by clicking
   the field, typing, Enter. `references/screen-control-playbook.md` has
   value entry, drags, focus rules, and dialog handling.
3. Screenshot and zoom the result. Compare against what the manual says
   should have happened.
4. If nothing changed: check focus (Esc, click the area), the Computer
   MIDI Keyboard toggle (letters play notes when it is on), Key/MIDI Map
   mode (colored overlay), and a modal dialog. Retry once with the menu
   path instead of the shortcut. Then stop and report.

### 5. Verify by a second channel

| Change | Verify with |
| --- | --- |
| Track, clip, tempo, device parameter | `get_session_info`, `get_track_info`, `get_device_parameters` |
| File written (Save, Export, Bounce, Collect) | `ls -la` and the modification time; `afinfo` or `ffprobe` for audio length |
| Settings change | Reopen Settings and zoom the field; sample rate also shows in the Control Bar |
| Plug-in window edit | The plug-in's own readout, then the Live panel slider after Configure |
| Live-side error or MCP delivery | `tail -20` of `Log.txt` in the version's Preferences folder |
| Anything else | A zoomed screenshot taken after the action, with the Info View hovered on the control |

### 6. Report

In prose: what was changed (command, where, resulting value); what was
verified and how; what was left alone; anything the screen showed that
you did not expect; manual sections consulted. If a step was blocked by a
dialog, an un-granted app, or the click offset, say which step and what
the user can do.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Shortcut does nothing | Focus is in another area, or a dialog is modal | Esc, click the target area, retry; screenshot for a dialog |
| Letters play notes instead of commands | Computer MIDI Keyboard is on | Press M or click the keyboard icon in the Control Bar |
| UI is tinted orange or blue and clicks select controls | Key Map or MIDI Map mode | Cmd+K or Cmd+M to leave |
| Tab does not switch views | Use Tab Key to Move Focus is on | Option+1 / Option+2, or Navigate menu |
| Arrangement is silent while a clip plays | Session clip overriding the track | F10 (Back to Arrangement) |
| Clicks land above the aim point | Per-session click-offset bug | Measure with `cursor_position`, aim `y + offset`, prefer keys |
| Every click hits nothing | Un-granted app frontmost, or cursor on the other display | `open_application` Live; `switch_display`; move the mouse onto the display |
| Screenshot shows no Live window | Live on the other display, or not granted | `switch_display`; re-request access |
| Export button disabled | Neither Encode PCM nor Encode MP3 is on | Enable one |
| Exported audio is not what plays | Running Session clips render, not the Arrangement | F10 then export, or stop the clips |
| Plug-in missing from the browser | Not scanned or failed to load | Settings > Plug-Ins > Rescan; check `Log.txt` |
| Value typed into a field was ignored | Field was not in edit mode | Single-click the number, type, Enter |
| `live_manual.py` exits 3 | No network on first sync | Run `sync` once online, or set `LIVE_MANUAL_CACHE` to a synced copy |
| Playing through an amp sim lags in a big set | Delay compensation is applied to armed, monitored tracks | Options > Reduced Latency When Monitoring on, in each Set used for tracking (ask first; it is saved with the Set) |
| A set opens nearly silent, drum tracks dead | Plug-ins the set was built with are not installed here (e.g. KClip3 carrying track gain, Kontakt drums) | Read the missing-plug-in list in `Log.txt` and the device names; faders set low to feed a missing clipper are not wrong, the clipper is absent. Report, don't "fix" levels |
| A recording made an extra take lane or a noise clip on another track | That track was already armed | Delete the main-lane clip (`delete_arrangement_clip`), then `delete_take_lane_clip` and `delete_take_lane` (re-list with `list_take_lanes` between deletes; UI fallback if unavailable); check arm on every track first next time |

## Reference files

- `references/ui-map.md` — window anatomy, Control Bar groups, Session,
  Arrangement, Clip View, Device View, Browser, menus, dialogs, rig notes.
- `references/how-live-works.md` — the model: Sets and Projects, two views
  one track set, signal flow, clips and warping, devices and plug-ins,
  recording, export, CPU, Options.txt, and where the API stops.
- `references/keyboard-shortcuts.md` — Mac shortcuts verified against the
  manual, grouped by task.
- `references/screen-control-playbook.md` — access, seeing, aiming,
  typing values, focus, plug-in windows, dialogs, rig quirks, safety.
- `references/task-recipes.md` — step lists for export, save, reviewable
  edits to a shared set, settings, plug-ins, freeze and bounce,
  consolidate, warp, locators, groups, mapping, missing files.
- `scripts/live_manual.py` — sync, toc, search, show, shortcuts, status.
- `scripts/als_diff.py` — read-only comparison of two `.als` sets: tracks
  added and removed; per track, name, top-level devices and on/off (devices
  inside racks are not compared), input routing, audio output routing,
  monitoring, volume, pan, mute, solo, sends, arm, clips (take lanes
  included); main track, tempo, locators. Exit 0 = no differences in those
  fields, not that the sets are identical (MIDI output routing, devices
  inside racks, device parameter values, clip length, gain, warp and notes,
  automation, and set-level options such as `LatencyCompensation` are not
  compared).
