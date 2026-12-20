---
date: "2026-07-08 00:00"
title: "CNC Machining from First Principles"
description: "CNC machining from first principles: coordinate systems, G-code, CAD/CAM with FreeCAD, and open-source machine control, with real cuts and real numbers."
---

# Exploring CNC

<img src="images/exploring_cnc.png" alt="Exploring CNC" class="img-responsive-right" width="300">

A CNC router turns a digital model into a physical part. The question is whether you understand what's happening between the model and the cut, or you're just clicking "generate toolpath" and hoping.

This site documents an open-source CNC workflow from first principles: designing in FreeCAD, generating toolpaths, understanding the G-code that comes out the other end, and driving the machine with Universal Gcode Sender. The aim is to explain why the workflow is built the way it is, not only how to follow a setup guide.

## Who This Is For

Anyone starting out with a hobbyist CNC router, whether a new build, a used machine, or a kit, who wants to actually understand the process instead of copying setup videos. No prior machining or CAD experience assumed.

## Where Do You Start?

Articles are grouped into **topics**, the subjects of CNC work, like coordinate systems and toolpaths. Each article carries a difficulty tag (Beginner, Intermediate, Advanced) so you can gauge its depth at a glance. Start wherever your machine and your questions are.

<div class="grid cards two-col" markdown>

-   :material-flag-checkered: **New to CNC?**

    ---

    Start at the very beginning, with no prior knowledge assumed.

    [:octicons-arrow-right-24: Start with Axes and Coordinate Systems](axes_and_coordinate_systems.md)

-   :material-file-code: **Staring at a generated file?**

    ---

    Learn the small vocabulary behind every G-code file.

    [:octicons-arrow-right-24: Start with Reading G-code](reading_gcode_basics.md)

</div>

---

## Topics

**Machine Foundations**

- [Axes and Coordinate Systems](axes_and_coordinate_systems.md) — what X, Y, and Z mean, and why the machine needs two separate zeros

**Reading G-code**

- [Reading G-code](reading_gcode_basics.md) — the small vocabulary behind every generated file, and why modal state matters

## Part of the BradPenney.io Network

This site is part of a family of progressive technical learning resources:

- [Exploring Electronics](https://electronics.bradpenney.io) — Electronics and physical computing from first principles
- [Exploring Radio](https://radio.bradpenney.io) — Canadian amateur radio from first principles, from the Basic exam onward
- [Exploring Linux](https://linux.bradpenney.io) — Linux for developers and platform engineers
- [Exploring Python](https://python.bradpenney.io) — Python automation for platform engineers
- [Exploring Computer Science](https://cs.bradpenney.io) — CS theory for working engineers
- [Exploring Kubernetes](https://k8s.bradpenney.io) — Kubernetes for platform engineers

## Subscribe by RSS

New articles publish straight to the [RSS feed](https://cnc.bradpenney.io/feed_rss_created.xml), with no algorithm and no email required.

<a href="https://iheartrss.com/"><img src="https://iheartrss.com/iheartrss-dark.svg" alt="I ♥ RSS" width="88" height="31"></a>
