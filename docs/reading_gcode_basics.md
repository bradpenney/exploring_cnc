---
date: "2026-07-09 09:30"
title: "Reading G-code: What Those Lines Actually Mean"
description: "A generated G-code file looks like a wall of numbers. Learn the handful of G and M words behind nearly every line, and why modal state changes what comes next."
---

# Reading G-code

!!! abstract "Beginner"
    No prior CAD, CAM, or machining knowledge required.

**G-code** is the plain-text language a CNC controller reads: one instruction per line, telling the machine where to move, how fast, and when to run the spindle. Most of it isn't written by hand. A **CAM** (computer-aided manufacturing) program works out the cutting paths for a part, and its **post-processor**, the last step, writes those paths out as G-code in the dialect a particular controller understands. Open a `.gcode` or `.nc` file straight out of one and it looks like noise: thousands of lines of letters and numbers, with at most a few comments.

G-code's vocabulary is small, a lot smaller than a file suggests. What makes a real file feel unreadable is volume: a single curved cut gets flattened into hundreds of nearly identical lines. Once you can see past that, a 2,000-line file reads as a flat list of "go here, then here, then here."

By the end of this article, you'll be able to open a generated file and tell what it's doing without reading every line.

---

## A Line Is Just a Set of Words

Every line of G-code is built from **words**, each a letter followed by a number. Anything after a semicolon `;`, or between parentheses `( )`, is a **comment**: the controller skips it, and GRBL accepts both styles. The annotated lines below use `;`. They assume work zero, the point you set on the stock in [Axes and Coordinate Systems](axes_and_coordinate_systems.md), at a top corner of the stock:

```gcode title="A Few Lines from a Real Toolpath" linenums="1"
G21               ; (1)!
G90               ; (2)!
G54               ; (3)!
G0 X0 Y0          ; (4)!
G1 Z-5 F300       ; (5)!
G1 X50 F800       ; (6)!
M5                ; (7)!
```

1. `G21`: every number is in millimeters. `G20` switches to inches. GRBL starts in millimeters, but a file should say which it means: the same `Z-5` is 5 mm in one mode and 5 inches in the other.
2. `G90`: absolute positioning, so every coordinate is measured from work zero, not from wherever the machine last was.
3. `G54`: use the work coordinate system you set.
4. `G0`: a rapid move, at the machine's top speed, with nothing being cut. This one returns to work zero in X and Y.
5. `G1`: a straight move at a set **feed rate**, the speed the bit moves through material, so this is an actual cut. It plunges straight down to `Z-5` at 300 mm/min.
6. Still `G1`; the only thing that changed is a new feed rate, `F800`. The move cuts a straight line out to `X50`.
7. `M5`: stop the spindle.

???+ info "Definition: Modal Command"
    A **modal** command stays in effect on every line after it, until it's explicitly changed. `F300` on line 5 stays active until something sets a new feed rate, which is what happens on line 6.

    So a line without an `F` doesn't mean "no feed rate"; it means "whatever feed rate was set most recently." The same holds for the **motion mode** (`G0`, `G1`, `G2` or `G3`, whichever was last), the units, and the active work coordinate system.

---

## The Small Vocabulary Behind Almost Everything

<div class="grid cards two-col" markdown>

-   :material-cursor-move: **`G0` / `G1` — Movement**

    ---

    **Why it matters:** every cut is movement. `G0` rapids between cuts with no cutting; `G1` feeds in a straight line while cutting. GRBL moves a rapid in a straight line too, but not every controller does: some move each axis at its own top speed, so the path can bend.

    **Tell:** a `G1` paired with a small `Z` move is almost always a plunge into the material.

-   :material-vector-curve: **`G2` / `G3` — Arcs**

    ---

    **Why it matters:** curves aren't always flattened into tiny straight segments. `G2` (clockwise) and `G3` (counterclockwise) can cut a true arc in one line.

    **Tell:** look for an `I`/`J` pair alongside the endpoint: that's the arc's center, relative to the start point. `I` and `J` are X and Y offsets because the active **plane** is XY, set by `G17`, which GRBL starts in; `G18` and `G19` select the other two planes.

-   :material-crosshairs-gps: **`G54`–`G59` — Work Offsets**

    ---

    **Why it matters:** these select *which* work zero is active. Covered in full in [Axes and Coordinate Systems](axes_and_coordinate_systems.md).

    **Tell:** usually appears once, near the top of a file, right after `G90`.

-   :material-power: **`M3` / `M5` — Spindle On/Off**

    ---

    **Why it matters:** these bracket the cutting. `M3 S18000` starts the spindle at 18,000 RPM; `M5` stops it.

    **Tell:** `M3` near the top, `M5` at the very bottom: the "skeleton" of a job.

</div>

---

## Why a Generated File Looks Like a Wall of Numbers

A CAM program doesn't write G-code the way a person would. Ask it to cut a rounded pocket, and it may flatten that curve into hundreds of straight-line segments, each one a separate `G1` line moving the tool a fraction of a millimeter.

```gcode title="Excerpt from a Generated Pocket Toolpath (abbreviated)" linenums="45"
G1 X12.400 Y8.221
G1 X12.412 Y8.204
G1 X12.431 Y8.183
G1 X12.455 Y8.158
```

None of these lines has an `F`: the feed rate was set once, several lines earlier, and every line here inherits it. The coordinates barely change from line to line because that's how a smooth curve gets approximated, with many small straight steps standing in for one continuous arc.

This is the "volume, not complexity" problem. Individually, every one of these lines is trivial. There are just a lot of them.

---

## Reading Without Getting Lost

You don't read a generated file top to bottom like prose. Instead:

1. **Scan for `M` codes first.** They're rare and structural: `M3`/`M5` (spindle on/off) and `M2`/`M30` (end of program) mark the skeleton of the whole job. An `M6` tool change or a `G4` pause (a dwell) in the middle splits it into stages.
2. **Treat a run of `G1` lines as one continuous cut**, not as individual moves to inspect one by one. If the coordinates change by fractions of a millimeter, it's a curve being approximated.
3. **Watch for a new `F` or `S` value.** That's where the feed rate or spindle speed changes; everything between changes is more of the same.

<figure markdown>
![The shape of a job, as the Z axis moves over time. M3 S18000 turns the spindle on at safe height. A G0 rapid moves to the start point, never through material. G1 Z-5 at F300 plunges into the stock, a long run of G1 lines at F800 does the actual cut, then the bit retracts and a G0 rapid moves to the next area, where the pattern repeats. M5 turns the spindle off at the end. Read a file by its skeleton first: M3 near the top, M5 at the bottom, the G1 bulk in between.](images/reading_gcode_basics/job_skeleton.svg){ width="900" }
<figcaption>The profile is schematic; the codes and values are the example file’s own.</figcaption>
</figure>

That's the shape of nearly every job: spindle on, rapid into position, a long block of cutting at feed rate, then spindle off. Once you can spot that shape, the thousands of lines in between are the details of a cut you already understand.

---

## Safety: Read Before You Run

A file goes from your computer to the machine through a **sender**, a program that streams it to the controller line by line and shows what's happening. This site uses Universal Gcode Sender (UGS).

!!! warning "Preview Before You Cut"
    Preview every new G-code file in your sender's visualizer (UGS includes one) before running it on the machine. A mis-set work zero, or a rapid move that passes through material because `Z` wasn't lifted first, can snap a bit or gouge the **spoilboard**, the sacrificial board on the machine's bed. It happens in the first few seconds, at full rapid speed.

Before the first real cut of a new file, run it once in the air. Set work zero as usual, then set Z zero again a safe height above the stock, 25 mm or so, with the spindle off, and run the file: the whole job traces itself out above the material, so a wrong move shows up as a wrong move and not as a broken bit. Set Z zero back on the surface before cutting.

Know your stops too. **Feed hold** pauses the motion and can be resumed. The **emergency stop**, a large button that cuts power to the motors and spindle, is for when something is going wrong faster than a pause can help. Know where yours is before you press start.

!!! danger "Stay Near the Feed Hold on a First Run"
    The first time you run a file you didn't write yourself, keep a hand near the feed-hold or stop control and watch the first several moves closely. If the machine heads somewhere you don't expect, stop it. A wrong `G54` offset is cheap to fix before the bit reaches the stock.

---

## Practice

??? question "1. Missing Feed Rate"

    A line reads `G1 X20 Y10`, with no `F` anywhere on the line. What feed rate does the machine actually use, and why?

    ??? tip "Solution"
        Whatever feed rate was most recently set by an earlier `F` word. Feed rate is modal: it persists across lines until a new `F` value appears, so a line without one isn't running "no feed rate," it's running the last one that was specified.

??? question "2. Why So Many Lines?"

    One toolpath is a single straight cut; the other is a curved pocket. Why does the curved one produce vastly more lines of G-code?

    ??? tip "Solution"
        A straight cut is genuinely one motion, and one `G1` line covers it. A curve (unless the CAM post-processor emits true `G2`/`G3` arcs) has to be approximated as a series of very short straight-line segments, each one its own `G1` line. The line count reflects how the *shape* was approximated, not how long the cut takes: that depends on the length of the path and the feed rate.

??? question "3. Reading the Skeleton"

    A file has `M3 S18000` near the top and `M5` at the very bottom, with a large block of `G1` lines in between. Without reading every line, what do you already know about this file?

    ??? tip "Solution"
        The spindle spins up to 18,000 RPM before any cutting starts and stops at the very end, with the bulk of the cutting in between. What the skeleton alone can't tell you is whether the middle holds an `M6` tool change, a `G4` pause, or a second `M5`/`M3` pair; a quick search of the file for those codes settles it.

??? question "4. G0 vs. G1 for the Same Job"

    Explain why a job typically uses `G0` to rapid to `X0 Y0` at the very start, but never uses `G0` to plunge into the material for an actual cut.

    ??? tip "Solution"
        `G0` is a rapid move at the machine's top speed, with no regard for cutting forces, because it assumes the tool isn't touching material. That's fine above the stock, moving to a starting position. Plunging into material at rapid speed ignores the **chip load**, the thickness of material each cutting edge takes per revolution, and can snap the bit or stall the spindle. Any move that removes material has to be a `G1` (or `G2`/`G3`) at a set feed rate, never a `G0`.

---

## Quick Recap

<div class="grid cards two-col" markdown>

-   **G words**

    ---

    Motion and setup: `G0` rapid, `G1` feed, `G2`/`G3` arcs, `G54` work offset.

-   **M words**

    ---

    Machine on/off state: `M3`/`M5` spindle, `M2`/`M30` end of program.

-   **Modal state**

    ---

    A value (feed rate, motion mode, units, work offset) stays active until a line explicitly changes it. A line that doesn't mention it isn't turning it off.

-   **Read the skeleton first**

    ---

    Scan `M` codes for structure, then treat long runs of `G1` as one continuous cut rather than individual lines.

</div>

---

## What's Next

Files like the ones in this article come from CAM software. In FreeCAD, that's the CAM workbench (called the Path workbench before FreeCAD 1.0), which turns a model of a part into exactly the G-code you now know how to read.

---

## Further Reading

**Official Documentation**

- [LinuxCNC G-code Command Reference](https://linuxcnc.org/docs/html/gcode/g-code.html) — the full reference for every G and M code, including many not covered here
- [GRBL Wiki: Supported G-codes](https://github.com/gnea/grbl/wiki) — the specific subset of G-code a GRBL-based controller actually understands

**Related Articles**

- [Axes and Coordinate Systems](axes_and_coordinate_systems.md) — what `G54` and the X/Y/Z coordinates in this article are actually measured from

**Practical Tools**

- [Universal Gcode Sender](https://github.com/winder/Universal-G-Code-Sender) — the sender used throughout this site to preview and run G-code on the reference machine
