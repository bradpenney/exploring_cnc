---
date: "2026-07-09 09:00"
title: "Axes and Coordinate Systems: Where a CNC Router Thinks It Is"
description: "Every position a CNC router reaches is three numbers: X, Y, Z. Learn how machine zero, work zero, and G54 work together, and why a wrong zero ruins a cut."
---

# Axes and Coordinate Systems

!!! abstract "Beginner"
    No prior CAD, CAM, or machining knowledge required.

The first time you jog a CNC router, moving it by hand with the arrow keys in a sender program such as Universal Gcode Sender (UGS), you watch three numbers change on the screen: X, Y, Z. Every position the machine ever reaches is one set of those three numbers. A job adds speeds and spindle commands on top, but where the bit goes is always X, Y and Z, changing in a planned sequence. That sequence is written in **G-code**, the plain-text language CNC controllers read, covered in [Reading G-code](reading_gcode_basics.md).

The numbers themselves are simple. What trips people up is that the machine keeps track of **two different starting points** for them, and mixing the two up is a common reason a first cut goes wrong.

By the end of this article you'll know what the three axes physically mean, why the machine needs two separate zeros, and how to trace "it cut in the wrong spot" back to one of them.

---

## The Three Axes

A CNC router moves in three independent, straight-line directions:

- **X**: side to side
- **Y**: front to back
- **Z**: up and down, the direction the spindle or router plunges into the material

???+ info "Definition: Axis"
    An **axis** is a single line of independent travel the machine can move along, measured in millimeters (or inches) from a reference point. A 3-axis router, the kind most hobbyists start with, has exactly three: X, Y, and Z. Every position the machine can reach is a combination of a value on each.

Combine all three and you get a **coordinate**, a single point in space, written as `X10 Y25 Z-3`. Every position a CNC router is sent to is written this way.

The directions follow the **right-hand rule**: point your right thumb along positive X and your index finger along positive Y, and your middle finger points to positive Z, straight up, away from the table. So **up is positive**, and a depth into the material is a negative Z. `Z-3` in that coordinate means 3 mm below work zero, which is usually the top of the stock.

<figure markdown>
  ![Diagram showing machine zero at the home corner, work zero set on the workpiece corner, and the X, Y, and Z axis directions](images/axes_and_work_zero.svg){ width="480" }
  <figcaption>Machine zero is fixed to the machine frame and found by homing. Work zero (set with G54) is wherever you put it on your stock, and it's what your G-code coordinates are measured from.</figcaption>
</figure>

---

## Machine Zero: Found by Homing

Most hobby routers are driven by **stepper motors**, motors that turn in small fixed steps, one for each pulse the controller sends. Inside are [electromagnet](https://electronics.bradpenney.io/magnetism/) coils switched in sequence, and the motor reports nothing back: the controller knows where an axis is only by counting the steps it has sent. Power the machine off and that count is gone. So every time you power up, the machine has to re-establish a reference point before it can trust any coordinate.

That's what **homing** does. The machine drives each axis toward a **limit switch**, a small switch mounted at the end of the axis's travel that closes when the carriage reaches it, read by the controller like [any other switch input](https://electronics.bradpenney.io/pull_resistors/). When the switch triggers, the controller treats that exact point as **Machine Zero**. Sometimes called the Machine Coordinate System (MCS), this zero is fixed to the physical frame and never moves.

!!! warning "Always Home Before You Do Anything Else"
    Without homing, the controller has no reference: it can only trust whatever position the machine happened to power on at. A job or a long jog from that guess can drive an axis past its physical limit, which can strip a belt, make the motors skip steps, or run the spindle into the frame. Home at the start of every session.

---

## Work Zero: Where Your Part Actually Begins

Machine zero is fixed to the frame, so it's rarely what you work from: your stock isn't bolted to a fixed spot on the frame. It moves every time you clamp down a new piece of wood or aluminum.

That's the problem **Work Zero** solves. You jog the machine to a specific point on your actual workpiece, usually a corner at the top surface, and tell the controller "this is X0 Y0 Z0." In GRBL, the open-source firmware that runs most hobby routers, and in most other hobby controllers, that's stored as a work coordinate system offset, most commonly `G54`.

???+ info "Definition: Work Coordinate System"
    A **work coordinate system** (WCS) is an offset from machine zero that you define yourself, tied to your workpiece rather than the machine frame. `G54` is the first and most commonly used of several available slots (`G54`–`G59`), which lets you store multiple work zeros, handy if you have several fixtures set up at once.

    Every coordinate in a G-code file is measured **from work zero**, not machine zero. That's the whole point: the same G-code file cuts correctly no matter where on the table your stock happens to be clamped, because the file only knows about `G54`, and you're the one who tells the machine where `G54` is today.

<figure markdown>
![Two zeros on a machine bed, seen from above. Machine zero sits at the home corner of the frame: it is found by homing and never moves. Work zero, G54, is set on a corner of the stock, which moves every time it is clamped; G54 is stored as an offset from machine zero. The order: home the machine, once per session; jog to the stock and set G54, usually at a top corner, every new clamp; run the G-code, with every coordinate measured from G54, every job. If the stock shifts, redo step 2, not step 1.](images/axes_and_coordinate_systems/work_zero.svg){ width="900" }
<figcaption>Homing happens once; work zero moves with the stock.</figcaption>
</figure>

Machine zero only shows up once, at the very start. After homing, everything else (jogging, setting work zero, running the job) happens relative to whatever `G54` you set.

X and Y are easy to set by eye: jog until the bit sits over the corner. Z needs more care, because the bit has to stop exactly at the surface. Two methods are common:

- **The paper method.** Slide a sheet of paper under the bit and lower Z in small steps until the bit just grips the paper. The paper adds about a tenth of a millimeter, close enough for most woodworking.
- **A touch plate.** A metal plate of known thickness sits on the stock, with a clip on the bit. The controller lowers Z slowly until the bit touches the plate and closes the circuit, then sets Z zero by subtracting the plate's thickness. It's repeatable and doesn't depend on feel.

You also choose *which* surface is Z zero. The top of the stock is the usual choice, because depths are then measured from the surface you're carving. The other choice is the **spoilboard**, the sacrificial board screwed to the machine's bed that the bit is allowed to cut into slightly. Zeroing on the spoilboard makes a cut all the way through the stock reliable even when the stock's thickness varies. Whichever you choose has to match the choice made when the G-code file was generated.

---

## Why Getting This Wrong Ruins a Cut

A common beginner mistake isn't a math error: it's forgetting that work zero belongs to the stock, not to the machine. GRBL saves the `G54` offset in its permanent memory, so it survives a power-off. Re-clamp the stock in a slightly different spot, bump it, or start tomorrow's job on a new piece without setting `G54` again, and the machine runs the G-code exactly as written, measured from yesterday's starting point.

!!! danger "A Bad Zero Can Break a Bit at Full Speed"
    With work zero wrong, the first moves of a job can drive the bit into a clamp, plunge it into the spoilboard at full rapid speed, or cut in the wrong place on the stock. A carbide bit that hits a steel clamp can break, and the pieces leave the spindle fast. Before running any job, jog to `X0 Y0` and check by eye that the bit is sitting where you expect it on the stock.

Whoever writes a G-code file, by hand or in CAM (computer-aided manufacturing) software, decides where work zero is, commonly a corner of the stock at its top surface. If you're following along on your own machine, the zero you set has to match that choice before you press start.

---

## Practice

??? question "1. Machine Zero vs. Work Zero"

    What's the difference between machine zero and work zero, and why can't a G-code file just always be written relative to machine zero?

    ??? tip "Solution"
        Machine zero is fixed to the machine's frame and found by homing; it never moves. Work zero is wherever *you* set it on your actual workpiece, usually via `G54`.

        A G-code file can't safely use machine zero because your stock isn't in a fixed position relative to the frame: it moves every time you clamp a new piece of material. Writing the file relative to work zero means the same file cuts correctly regardless of exactly where on the table the stock is clamped, as long as you set `G54` correctly each time.

??? question "2. Re-clamping Mid-Job"

    You home the machine, set work zero on your stock, and start cutting. Halfway through, you pause because the workpiece has shifted slightly and needs to be re-clamped. What do you need to redo before resuming, and why?

    ??? tip "Solution"
        You need to set work zero (`G54`) again on the workpiece in its new position. The stock moved relative to the machine frame, so the old work zero no longer points at the same physical spot on the material. Resuming with the old `G54` value would cut everything offset by however far the stock shifted. Homing does *not* need to be redone, because machine zero hasn't changed; only the work offset has.

??? question "3. Why Home Every Time?"

    The machine was used yesterday in exactly the same way. Why does it still need to be re-homed today, instead of just remembering where it was?

    ??? tip "Solution"
        Stepper motors report nothing back, so the controller knows its position only by counting the steps it has sent from a known reference point. The moment the machine powers off, that count is lost. GRBL keeps the *offsets* such as `G54` in permanent memory, but an offset is only useful once the controller knows where machine zero is. Homing re-establishes that by driving each axis to its limit switch, the only way the controller can be certain where it is.

??? question "4. G53 vs. G54"

    A friend mentions that GRBL also supports `G53`, which moves in machine coordinates instead of work coordinates. When would you actually want to use that instead of `G54`?

    ??? tip "Solution"
        `G53` is useful for moves that refer to the machine frame itself rather than your workpiece: for example, sending the spindle to a fixed tool-change or parking position that's always in the same physical spot on the machine, wherever the current work zero is set. In GRBL it's limited: it applies only to the line it's on, and only together with a `G0` or `G1` move (`G53 G0 Z-5`, for instance), so it isn't a general way to work in machine coordinates. Nearly every move in everyday cutting is relative to your stock via `G54`.

---

## Quick Recap

<div class="grid cards two-col" markdown>

-   **Axes (X/Y/Z)**

    ---

    Three independent lines of travel, following the right-hand rule, with up as positive Z. Every position the machine can reach is a combination of a value on each.

-   **Machine Zero**

    ---

    Fixed to the machine frame and found by **homing**, which has to happen every time the machine powers on.

-   **Work Zero (G54)**

    ---

    Set by you, on your actual workpiece, with the paper method or a touch plate for Z. This is what every coordinate in a G-code file is measured from.

-   **The Failure Mode**

    ---

    GRBL remembers the old `G54`, so stock that moves or changes without a new work zero runs the same file against the wrong starting point.

</div>

---

## What's Next

The next article, **[Reading G-code](reading_gcode_basics.md)**, shows how these two coordinate systems appear inside a real G-code file, and why a generated file can look like a wall of numbers even though the vocabulary behind it is small.

---

## Further Reading

**Official Documentation**

- [GRBL Wiki](https://github.com/gnea/grbl/wiki) — homing cycles, work coordinate systems, and the specific G-code subset GRBL-based controllers understand
- [LinuxCNC G-code Overview](https://linuxcnc.org/docs/html/gcode/overview.html) — a deeper, controller-agnostic explanation of coordinate systems and modal state

**Related Articles**

- [Reading G-code](reading_gcode_basics.md) — how `G54` and axis coordinates show up line by line in a generated file
- [Magnetism and Electromagnetism](https://electronics.bradpenney.io/magnetism/) — the electromagnets inside a stepper motor, on Exploring Electronics

**Reference Hardware**

- [Inventables X-Carve](https://www.inventables.com/technologies/x-carve) — the reference machine used for examples on this site
