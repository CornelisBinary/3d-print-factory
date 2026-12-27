# Working efficiently

The way of working: computing, agents and tokens. Change a rule here and do not repeat it elsewhere. Only add a rule when a measurement or a mistake gives reason to.

## Computing

- Start heavy builds, renders and slices with `.venv\Scripts\python.exe -B shared\run_limited.py script.py arguments`. It handles the queue, priority, cores and memory limit. The limits are at the top of that file.
- Build only what has changed, and first collect all corrections for that part.
- Look at shapes in a quick sketch without joining the parts. Make an image from an STL that already exists.
- Only build STEP, 3MF and slice when the shape is final. Test the chain with the smallest part first.

## Modelling

- Keep expensive building blocks with `stored_in` from `shared/storage.py`. A change in the code or sizes makes a new version by itself.
- Follow the [design rules](DESIGN-RULES.md) before you build. That saves the most extra builds.
- Take the STL accuracy from `shared/settings.py`.
- Does shared code get a new option? Keep the old behaviour as the default, otherwise other models have to be redone.

## Checking

What you measure and in which order is in [CHECKING.md](CHECKING.md).

- Besides those steps, only run checks that `PROJECT.md` or the assignment names, and repeat them only after a change that affects them. Never skip a required check.
- Measure on the mesh if that is enough, without 3D booleans.

## Agents and tokens

- One active agent per project, with at most three projects at the same time. The builder does not write its own check: it hands over to an independent checker, who then becomes the active agent. Every file has one owner. By default, one heavy compute job runs at a time across all projects.
- Give follow-up work to the agent that already knows the subject.
- Is a package missing? Do not build around it. Install an optional part of trimesh yourself with `uv` and put the version in `requirements.txt`. Ask permission first for other packages.
- Read only what is needed and let scripts show a short summary.
- Be economical in everything: reasoning, context, agent calls, file reads, searches, diagnostics, checks, builds, renders, slices, reports and retries. Choose the smallest approach that meets the requirement, without speculative tests or variants.
- Reuse existing evidence. Limit time and output beforehand, and stop when the cost is unexpectedly high. Never rerun an unchanged job or wake an idle agent for status.
- Required checks stay. If one is too costly now, defer it and report that it is still open.
- Stand-up: for every 15 minutes of active work, the coordinator gives one combined update at the next work checkpoint: `result | blocker | next step`. Each agent supplies one line from evidence it already has. No polling, timers, idle turns, extra checks or duplicate status.
- Report a blocker immediately. Report a finished assignment once, briefly, with problems first.
- Is the delivery of a message to the coordinating agent not confirmed? Send the same message again, with "repeat" above it, until sending is confirmed. Wait a little longer between attempts (1, 2, 5 minutes) and meanwhile continue with work that does not wait for an answer. A duplicate message is no problem, going silent is.

## Measured

| Measure | Before | After |
| --- | --- | --- |
| Fewer points per curve (figure h) | 142 s | 75 s, deviation 0.01 mm |
| Unchanged figure again, from storage | 75 s | 3 to 4 s |
| Coarser STL grid (car) | 5.2 MB | 1.5 MB |
