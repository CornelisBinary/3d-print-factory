# Rules for working in this repository

These rules apply to every assignment in this repository. Work in the folder of the project concerned. A more specific `AGENTS.md` may add project details, but may not weaken the approved requirements or checks without permission.

If `projects/LOCAL.md` exists, read it first: it holds notes for this computer only.

## Where things go

- A new project goes in `projects/<name>/`. Start by copying the [project sheet](templates/PROJECT.md) there as `PROJECT.md`. Its builds go in `projects/<name>/build/`.
- Git ignores everything in `projects/` except its README. GitHub only gets the shared tools, guides, templates and `examples/`.
- Copy print files, a preview and a short `README.txt` to `examples/<name>/` once the build has passed its checks and the user wants to publish it. Keep local paths and personal data out of anything Git tracks.
- Commit or push only when the user asks for it.
- Write all files in English, including new projects. Chat with the user in the user's own language.

## From assignment to design

- First record the purpose, use, manufacturing method, units, critical sizes, clearances and acceptance criteria. Separate requirements from assumptions. Ask beforehand about missing information that changes the fit, safety or manufacturability. Ask before changing approved sizes or tolerances.
- Use the terms from the assignment for parts and fits. Keep design sizes in one place in the source; independent acceptance tests measure against the agreed requirements, not against the same parameters as expected outcome.
- For important changes to geometry or fit, keep the design and the acceptance check separate. With two agents, the first builds the model and the second only gets the requirements and the function interface. The CAD agent does not change the independent checks. Raise doubts about a check, and stop after three failed full validation attempts, unless the user agrees on another limit beforehand.

## DDD-lite: split when it helps

The layers are explained in [README.md](README.md#how-a-project-is-structured-ddd-lite).

- Start small: one model module is enough as long as the design rules and the result can be followed at a glance.
- Once calculations or variants are reused, give design concepts such as fit, clearance, wall thickness and reference plane an explicit name. Use small immutable dataclasses only when several values or invariants belong together.
- Split further only with several parts that have their own rules, repeated build steps or several export formats: `domain` for requirements and calculation rules without file access, `geometry` for the CAD shapes, `build` for the order and `export` for file formats. Dependencies point inwards: the rules know no CadQuery, exporter, slicer, CLI or printer. Do not make simple projects create every layer; a model file, `build.py` and a separate `check.py`, without `domain`, is often enough.
- Share code between projects only when at least two existing projects demonstrably need the same rule or action. `shared/` contains no design sizes of a project. After a change there, find which projects import the module and check them all. No DI container, event bus, repository layer or general CAD framework without a concrete reason.

## Measuring, optimising and delivering

- Measure the agreed properties: for example valid solids, dimensions, clearances, contact and interference in the relevant positions. Check the delivered files by reading them in again. For a critical fit, add a negative check where possible, for example a filled hole that the test must reject.
- Optimise against a measured starting point, on the same input and within the same accuracy. Check again what the change affects. Do not report a speed-up or improvement without evidence. Keep CAD measurements, slicer behaviour and physical print or load tests apart.
- For repeatable assignments, record the exact build command, tool versions and output folder. Keep source and generated files separate. Bundle only checked output in a new `build/run-…/`; failed builds do not replace successful output. A name after the date and time is allowed, for example `build/run-…-test-print/`.
- Keep slicer projects (3MF) only in the folder of the build they belong to. An unchanged 3MF, in `templates/` or in the project's own reference folder, may serve as the source of slicer settings. Files the user saved in the slicer are the user's work: do not overwrite or delete them.
- Use millimetres for numerical 3D-print designs, unless the assignment says otherwise. Separate the assembled position from the print position where needed. For requested neutral 3MF output, use Core 3MF without a printer profile and check scale, mesh and orientation. Adjust a fit based on a test piece and new measurements, not on its appearance.
- Follow the [design rules](guides/DESIGN-RULES.md) when drawing and check according to [CHECKING.md](guides/CHECKING.md). Print profiles and STL accuracy are only in `shared/settings.py`.
- Follow [Working efficiently](guides/WORKING-EFFICIENTLY.md) for builds, renders, slices and dividing work between agents.
- For print assignments on the Centauri Carbon 2, read [the ElegooSlicer guide](guides/ELEGOOSLICER-CC2.md). If needed, deliver a separate slicer project with the measured settings, next to the neutral CAD exports.
- On Windows use `.venv\Scripts\python.exe` from the repository root, not the bare command `python`. Setup is in [README.md](README.md#set-up).
- Work locally on the existing computer by default. Do not start a printer, upload, Git publication, new cloud environment or change to remote access without explicit permission.
