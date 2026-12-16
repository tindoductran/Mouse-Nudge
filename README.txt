Mouse Nudge 3.9 Beta 6  |  Experimental pointing assistant

GET STARTED
Extract the complete ZIP. Close older copies before starting.
On Windows, double-click Mouse Nudge.exe in the standalone build.
Keep its _internal folder next to it. The standalone build includes Python.

For the Python edition, double-click Start Mouse Nudge.cmd.
Requires Python 3.10+ with Tcl/Tk and the launcher or PATH option.
https://www.python.org/downloads/windows/
No pip packages, cloud services, admin privileges or AI subscription needed.
Keep the app running while using it. Closing it stops assistance.
On other systems with Python and Tk, python3 MouseNudge.py opens practice only.

BUILDING THE WINDOWS EDITION
Use Build Windows ZIP.cmd in the extracted Python edition. Wait for
"Startup check passed." Open Release and extract the new beta6 Windows
ZIP into a fresh folder. Keep the EXE and _internal folder together.
If the build stops, check Build-log.txt. The log can include local folder
names. Review it before sharing. If Tk itself fails to open, repair your
Python installation with Tcl/Tk enabled, then rebuild.

LAST CLICK
Example: You 80% (400 px) / Assisted 20% (100 px) / Total 500 px.
The floating stats panel shows the most recent moving click in enabled
desktop apps. The main window shows the selected layout or Practice.
A stationary click leaves the last moving result visible. These values
stay in memory only and work with the path drawing turned off.

Distance follows the sampled cursor route since the previous click,
a three-second rest or the start of tracking. Turning and backtracking
count. Every confirmed assist counts, even when it was unhelpful.
The percentages measure cursor travel, not physical hand motion or time
saved. Use Net saved px to judge whether assistance helped.

COMBINED MODE (DEFAULT)
A Magnetic nudge starts the approach when eligible. Smaller power steering
boosts continue while you aim toward the group. When it narrows, another
Magnetic nudge can take priority. No two assists fire on the same sample.
Both use one strength slider and share the steering sweep limit below.
The white number beside a click counts all assisted segments in its path.
Tiny nudges still use green, coral or gold according to their effect.
Select either individual mode from Assistance to compare.

POWER STEERING
Magnetic + Power steering starts selected at 50%. Choose Power steering to try ongoing
assistance toward the same predicted spot or group, including a smaller
group as the forecast narrows. Compare the two modes on the practice board.
Click Start before each sweep to begin a fresh trail.

The boost uses forward hand travel, direction and speed. At 50% a well
aligned 20 px of hand movement can earn about 10 extra pixels. Credit is
bounded and the boost tapers near the goal. It requires fresh movement
and a clear prediction. No three-step limit applies in this mode.
The sweep budget is 208 px at 32% and 325 px at 50%. Zero disables boost.
Watch net saved pixels and coral arrows as well as the green sections.

FIRST RUN
Try Practice first. Keep the combined mode at 50%, click Load demo, click Start,
then move toward A and click. Press Esc to pause. Hold Shift to bypass.
If upgrading, the existing MouseLeap folder is reused. Your previous
history and exclusions carry over. Do not run two versions together.

ENABLE ALL APPS
Use Exclusions first to skip sensitive programs or drawing tools. Enter
an executable name or switch to the program during the five-second timer.
The list stays in %LOCALAPPDATA%\MouseLeap\exclusions.json between runs.
Excluding a browser covers every tab. Exclusions do not erase past data.

Check Enable all apps to learn click locations in eligible foreground
programs, including ones opened later. Mouse Nudge skips its own process,
unidentified programs and selected Windows system programs. Uncheck to
return to individual selections. Disable all apps clears session access.
Each launch starts with desktop access off. Choose Highlight for preview only.

CLICK PATHS
Show path after click starts on. In Magnetic, load the practice demo,
click Start, move toward A and click again. The blue line shows the
sampled route. The latest click is marked by a white diamond.
Green arrows brought the pointer closer to that click. Coral arrows
moved it away. Gold arrows made no difference. No arrow means no
confirmed nudge on that path. The trail disappears after 1.25 seconds
or when replaced. Long paths are simplified in memory and never saved.
The route starts at the last click or the latest resting spot in the
same window. Rest for 3 seconds within 6 pixels, even before a first click.
Only the route after that pause is shown. Shorter rests of at least
the selected pause threshold keep the trail intact and score earlier nudges against the rest.
Choose Pause threshold on the practice board. The default is 300 ms,
twice a rough 150 ms correction time. It is a starting estimate. No
personal reaction time is measured. The setting is remembered across
sessions and controls both purple rings and scoring in every enabled app.
Choose a longer interval if brief hesitations appear as destinations.
At three seconds the latest rest becomes the new start, with a purple ring.
No rest adds a click or trains a target. Leaving the
tracked area, dragging or switching windows can reset the trail.
Disabling paths leaves the ring, assistance and stats independent.

WINDOWS STATS PANEL
The Stats panel dropdown is at the top of Mouse Nudge. The small floating
panel sits just above the bottom right corner of the primary work area.
It stays available while Mouse Nudge is minimized. It never accepts clicks.

  Always visible    Stay on top while you work.
  Hide on hover    Default. Move into the panel to hide it, away to restore.
  Hidden           Keep recording stats with no panel.

The upper row combines all stored desktop layouts. The lower row combines
layouts for the currently focused, enabled program. It reads No active app
when Mouse Nudge or an unselected program has focus. Net saved px measures progress toward clicks or rests. Assisted px includes all confirmed movement.
Nudges counts pointer assists. Hits shows correct / evaluated predictions.
Practice is excluded. Pausing stops learning and assistance.

Clear Show target ring to hide the predicted oval without changing the
assistance mode. In Magnetic, Power steering or Teleport, the pointer can still move.
Highlight still evaluates predictions but never moves the pointer.
Use Esc to pause. To turn off all display aids while continuing to work,
clear Show target ring and Show path after click, choose Hidden, then minimize the main window.
These display settings persist in %LOCALAPPDATA%\MouseLeap\display.json.
The original spots.json stays in use. Removing learned data does not change
the display preferences.

TRY IT IN 30 SECONDS
Close any older copy first. Existing learned layouts are reused automatically.
1. Press Load demo. Start in Highlight. Move from Start toward tab A.
   Watch the mint oval go from five locations to a pair to one spot. Try
   the same motion toward E. Watch the number below the board change.
2. Select Magnetic and repeat. Try 32%, then 50%. A higher percentage covers
   more ground. Keep the movement threshold unchanged to compare strengths.
3. Reset practice and click A and B once each. The pair is now eligible.
   Click C, D and E to grow the group. Resizing resets the practice board.
   Desktop layouts are separate. The heatmap shows nested groups.

HOW ADAPTIVE GROUPS WORK
Mouse Nudge clusters click locations by distance. From farther away the
whole area is a candidate. Closer in, it compares smaller areas using
your current direction. If you aim between two spots, the oval can stay
around both. A clear approach can narrow to a single location even when
you have only clicked it once within a group. The sizes depend on your
history, distance, speed and aim. Some steps can be skipped.
Magnetic can give up to three nudges in a continuous sweep. After the first
one, it needs fresh movement pointing at a smaller subset. The nudges share
one total travel cap. They don't automatically advance you through a group.
These are estimated locations. Mouse Nudge cannot identify or follow actual
tabs if they change position. Use Shift to bypass, Esc to pause.

SETTINGS
Magnetic strength ranges from 0 to 90%. Power steering uses the same slider for its boost.
Zero gives a highlight without a nudge. The percentage is the maximum share
of the distance to the near edge of a group, or to an individual spot.
The sweep cap grows from 105 px at 32% to 295 px at 90%. Nudges taper for short
distances and leave at least about 40 px of final steering. If you overshoot,
try 15-25%. If predictions seldom trigger, lower the movement threshold.
Movement settings start fresh each launch. Display preferences and saved desktop models persist.

Group nearby clicks sets the maximum neighbour distance, initially 140 px.
Two clicks in total can qualify an area, including one click on each of
two distinct nearby controls. For wider tabs try 180 or 220 px. For compact
toolbars try 50 or 90 px. Very long chains split into separate groups.
Teleport still requires three clicks on one individual spot. Choose Off to disable grouping.
Windows shows a half-opacity, click-through oval around the learned area.
The practice canvas approximates half opacity with a fine dotted pattern.

USE IN A WINDOWS APP
Start with Highlight in a low-stakes program like Calculator. Press Enable
app in 5 seconds and switch to that app. The executable name should appear
in Mouse Nudge. This opts in that program's windows for this session only.
Repeat to add another program. Leave drawing apps, games, password managers,
payment and other sensitive windows disabled. Use a normal mouse with
standard buttons. This version does not detect stylus hovering, ClickLock,
remote input, or drawing modes without a mouse button held.

Repeat ordinary left-clicks at a few fixed spots. Clicks are clustered within
19 pixels, so very close controls may blend. Two nearby clicks qualify a group or spot.
Combined mode starts selected. No desktop program is enabled at launch.
Choose Highlight to prevent pointer movement before enabling apps.
The mode and threshold apply to all enabled apps. Shift bypasses while held.
Esc pauses until Resume. Escape still reaches your active app. Disable all
apps clears permissions. Quit by closing Mouse Nudge.

The model uses the program's executable basename, window size and maximized
state. It follows a window moved around a screen, but can't tell tabs,
documents or web pages apart. Changed toolbars can put a different button
under an old target. Avoid clicking before checking the target. Missed quick
clicks, hover effects and unexpected jumps are possible. Polling is imperfect.
Movement is suppressed for detected button holds and some window edges.
The app never generates a click. There is no safety guarantee.

HOW THE SCORE WORKS
A short rolling movement sample provides direction, speed, changes of speed
and path straightness. The predictor adds frequency, recency, transitions
from the previous spot and hit/miss history. It looks for a stable leading
candidate with a margin over runners-up. Magnetic uses the adjustable strength
and aims along your path toward the group boundary. Teleport aims at the learned centre.
A score is a ranking heuristic, not a probability. No screenshots, screen
recognition or external model are involved.

MEASUREMENTS
The top bar adds up all saved desktop layouts, even when practice is open.
Practice and forgotten layouts are excluded. Historical assisted distance,
nudges and learned layouts carry over. Old saved estimates appear separately
on the heatmap. Net and efficiency carry over from version 3.4 and later.

Every confirmed nudge immediately adds assisted pixels. A rest within
6 pixels for the chosen interval scores pending nudges against the resting spot.
If a valid left click comes first, its press point is used. Each nudge is
scored once, even with paths hidden. A rest is an estimate of intent.
Mouse Nudge measures how much closer the nudge brought you to that spot. It counts progress as beneficial and distance
lost as wasted. Net saved = beneficial minus wasted. Efficiency = net saved
divided by the length of scored nudges, from -100% to +100%. Sideways
travel can earn zero. A dash means no scored distance yet. Display values
are rounded. These estimates measure screen geometry, not time or hand travel.

The 1.5 second window applies only to prediction accuracy. Only clicks count
toward prediction accuracy. Changing window or layout, leaving the tracked area,
pausing, bypassing, dragging or using another button can cancel pending
nudges. These remain in assisted px but do not affect net or efficiency.
Pending positions are held only in memory. Practice uses the same rules.
Select a layout to disable that program or forget the layout. Erase all data
removes the saved models. Demo spots are synthetic examples.

PRIVACY
The app uses Windows polling, no global keyboard hook. It checks Shift,
Escape, mouse button state, cursor and foreground window metadata. It stores
aggregate click locations, counts, transitions and performance totals per
layout in %LOCALAPPDATA%\MouseLeap\spots.json (unencrypted). This can reveal
patterns of use. No raw paths of mouse motion, typed text, window titles,
screenshots or file contents are recorded. Models are limited to 100 layouts
and 160 clusters per layout. No network use or autostart. Run one copy.
To uninstall, close the app and delete its extracted folder. To remove
local history, exclusions and preferences too, delete the MouseLeap data
folder only if you no longer need those files in any version.

TESTING
In the Python edition, python -m unittest -v runs the model tests from the extracted directory.
The practice interface and model were checked on Linux. The Windows desktop
adapter and real-world prediction performance still need Windows testing.
