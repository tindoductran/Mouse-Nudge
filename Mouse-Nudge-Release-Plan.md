# Mouse Nudge 3.9 Beta 3

**A little nudge goes a long way.**

The first release should answer one question. When people use their usual apps, do they reach familiar buttons with fewer corrections? Net pixels give a clue. Ask people what they experienced too.

## 1. Try the renamed edition on your laptop

- Close MouseLeap. For a backup, copy the MouseLeap folder from %LOCALAPPDATA% somewhere private.
- Extract Mouse-Nudge-3.9-beta3.zip. Open Mouse-Nudge and double-click **Start Mouse Nudge.cmd**. This edition uses Python 3.10 or later with Tk.
- Check your existing totals, exclusions and pause threshold. The old and new versions share one profile. Run only one copy at a time.
- In Practice select Magnetic, leave strength at 32%, and choose Load demo. Click Start and move toward A. Check the trail. Repeat with assistance paused to compare how it feels.
- Enable one ordinary app using the five-second timer. Try a few familiar controls. Keep sensitive apps and precision tools excluded.

## 2. Make the tester download

Double-click **Build Windows ZIP.cmd** on Windows using a standard Python installation with Tk, pip and venv. Internet access is needed during the build. The script runs the tests, installs PyInstaller in a temporary environment, and creates two files in Release.

- Mouse-Nudge-3.9-beta3-Windows.zip
- Mouse-Nudge-3.9-beta3-Windows.sha256.txt

Wait for the “Built” message. If the build fails, keep the error and do not distribute any previous ZIP as this build. The portable build is unsigned. Do not ask users to disable Windows protections. Testers should extract the whole folder and launch Mouse Nudge.exe, keeping _internal beside it. They do not need Python.

## 3. Check the actual Windows ZIP before sharing

Extract into a new folder. Run the executable as a normal user. Check these items on each Windows version you intend to list.

- [ ] Launch with Highlight selected and desktop assistance off. Confirm the panel and window show Mouse Nudge.
- [ ] Confirm that only an enabled program receives assistance. Hold Shift to bypass. Press Esc to pause. Resume from the app.
- [ ] In Magnetic mode, move down, rest for a little over 300 ms and return to a familiar target. Look for a purple ring and check each arrow against its own destination. Repeat with a three-second rest.
- [ ] Try dragging and selecting text. Stop the release if assistance interferes with a drag or bypass fails.
- [ ] Hide the ring and trail, minimize the window and check that the counters continue. Try the panel's hide-on-hover mode.
- [ ] Check an excluded app with Enable all apps on. Verify no new learning or movement in it. Close Mouse Nudge and confirm that assistance stops.
- [ ] Restart and confirm that preferences carry over and desktop permissions start off. Try one other PC without Python if possible.

## 4. Run a small beta

Start with three to five volunteers. Have each person try ten repeated trips between two harmless controls, first without assistance and then with Magnetic at 32%. Have some people reverse the order. Record time, wrong clicks, and how often they had to steer back. This is an informal comparison. Avoid promising time savings or health benefits.

Ask for the Windows version, mouse or trackpad, app, mode, strength, pause threshold and an example of what felt right or wrong. Never request the user's local history files. Keep screenshots free of personal information.

## 5. Publish the free download

Use a GitHub repository you control for downloads and your existing Blogger site for discovery. Prepare the release as a draft until the Windows checks pass. In GitHub Releases choose Draft a new release, create the tag v3.9.0-beta.1 and use the title Mouse Nudge 3.9 Beta 3. Paste the included Release notes.txt, attach the Windows ZIP and checksum, and mark it as a pre-release. Verify the published download while signed out. Keep the whole working directory and personal settings out of the public upload.

On Blogger, link directly to the published release page. Put the demo and download near the top. Keep a copy of each tested ZIP. Give fixes a new version and list any known problems.

**Suggested Blogger title**

Mouse Nudge – Free Windows Mouse Assistant That Learns Where You Click

**Suggested opening**

Move toward a familiar button and watch what happens. Mouse Nudge learns where you click in selected Windows apps and can gently guide your pointer along the way. A brief trail shows which nudges helped, which moved you away and where you paused. You still make every click.

Start on the practice board, then try one app at a time. This free experimental beta runs locally. Its pixel counts estimate progress toward clicks and pauses. Your results depend on your habits and how often the layout changes.

**30-second YouTube demo**

- 0–5 seconds. Show a long trip toward a familiar button. Ask “Could your mouse meet you halfway?”
- 5–15 seconds. Switch to Magnetic and show the same trip. Freeze on a green arrow.
- 15–23 seconds. Move down to read, pause, then return to a tab. Point out the purple ring and the net counter.
- 23–30 seconds. Show Shift bypass and Esc pause. End with “Try Mouse Nudge free and tell me where it gets in your way.”

## References

[PyInstaller build options](https://pyinstaller.org/en/stable/usage.html) · [GitHub release instructions](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)
