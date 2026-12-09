# OHBM 2027 abstract (strawman)

Deadline Monday 2026-12-14, 11:59 pm EST.
Limits: the four sections plus figure captions total at most 650 words; title up to 150 characters, plain text, title case; up to 2 figures; up to 5 references, AMA style.
Count: the body is `awk '/^## Introduction/{f=1;next} /^## Figures/{f=0} f && !/^## /' abstract.md | wc -w`, plus the caption lines (`grep '^Caption' abstract.md | sed 's/^Caption: //' | wc -w`).
Framing: a software demonstration ("the software itself may be the result"), with the sweeps as evidence that it works; the abstract claims only what is done by the deadline, and the poster shows what lands by June.

## Title

Reproducible OpenNeuro Derivatives as Self-Contained Research Objects With BABS, mechababs, DataLad and con-duct

## Authors

TBD: Austin Macdonald, Yaroslav O. Halchenko, and the OpenNeuro derivatives group (to be invited).
Presenting author TBD.

## Introduction

OpenNeuro hosts over a thousand public BIDS datasets,^4 but few carry processed derivatives, and those that exist were made with differing tools, versions and options.
A researcher reusing them often cannot tell how they were produced, or recompute them.
We set out to produce derivatives for the whole archive as research objects that meet the STAMPED principles:^5 Self-contained, Tracked, Actionable, Modular, Portable, Ephemeral and Distributable.
We describe the open-source stack we built, and its first derivatives.

## Methods

**Layout: the BIDS study.** Each OpenNeuro dataset is wrapped in a BIDS study (`DatasetType: "study"`, BIDS 1.10.1): the raw dataset sits under `sourcedata/`, and each derivative is a DataLad^2 dataset under `derivatives/`, created in its final home and never moved.
The studies are members of one superstudy, OpenNeuroStudies.

**Decisions.** Options for each app (version, output spaces, processing level) are agreed in an open forum of OpenNeuro derivative producers and recorded with their rationale in a public opinions repository.

**Execution.** BABS^1 runs one containerized BIDS App over one dataset on an HPC cluster: each job clones its inputs into throwaway scratch, runs the container, and records the run with `datalad run` inside the derivative.
mechababs, which we developed on top of BABS, runs a campaign: app configurations × a cluster configuration × many studies.
The campaign, including a lock file that pins mechababs and BABS together, is committed inside the study.
A level-triggered reconciler advances each dataset × app pair by one step per pass (initialize, submit, merge), re-reading job state each time, so an interrupted campaign resumes where it stands; a failure stops that one pair for a human decision and leaves the rest running.

**Records.** con-duct wraps every job, recording its command, exit status, and memory and CPU use over time.

## Results

The result is a derivative that accounts for itself (Figure 2).
Each derivative carries the `datalad run` record of every job, the container, the configuration BABS composed, and the job's con-duct record; the study carries the campaign that made it: configurations, lock file, and a `datalad run` record of each initialize and merge (Figure 1).
Against STAMPED: the study is Self-contained (raw data, derivatives and campaign in one tree); content and history are Tracked by git and git-annex; run records make it Actionable; one derivative per app and dataset keeps it Modular; jobs run in Ephemeral scratch clones; and annexed content is Distributable from any storage that holds it.
Portability is partial: container bind mounts for licenses and templates remain site-specific.

As evidence, on the Unity cluster we ran fMRIPrep 25.2.5^3 at `--level full` on one subject from each of 27 OpenNeuro datasets, and FreeSurfer 8.2.0 on one subject or session from each of 31.
25 of 27 and 27 of 31 were merged.
The jobs' own records give FreeSurfer 8 a median of about 1.5 h on 2 CPUs, peak memory up to 48 GB, and about 1.9 GB of output per job.
Each failure was traced to a cause and reported upstream.
Completed derivatives were copied to a second site straight from cluster storage, re-running nothing.

## Conclusions

Processing an archive is less a compute problem than a bookkeeping one.
Separating the decisions (an opinions repository), the layout (BIDS studies) and the execution (BABS, mechababs, DataLad, con-duct) lets each evolve on its own, and makes every derivative traceable to the exact command, container and options that produced it.
The sweeps now continue from one subject to whole datasets.
All software and configurations are open source.

## Figures

**Figure 1 (proposed): layout and the two record homes.**
Caption: A superstudy holds BIDS studies; each study holds raw data, derivatives (DataLad datasets) and the campaign. mechababs records orchestration (initialize, merge) in the study; BABS records each containerized job inside the derivative.

**Figure 2 (proposed): anatomy of a derivative.**
Caption: One FreeSurfer 8 output file traced back through its job's run record to the command, container, configuration and environment lock that produced it, beside its con-duct record.

## References

1. Zhao C, et al. BABS: BIDS App Bootstrap. Imaging Neurosci. 2024. doi:10.1162/imag_a_00074 [verify]
2. Halchenko YO, et al. DataLad: distributed system for joint management of code, data, and their relationship. J Open Source Softw. 2021;6(63):3262. doi:10.21105/joss.03262
3. Esteban O, et al. fMRIPrep: a robust preprocessing pipeline for functional MRI. Nat Methods. 2019;16:111-116. doi:10.1038/s41592-018-0235-4
4. Markiewicz CJ, et al. The OpenNeuro resource for sharing of neuroscience data. eLife. 2021;10:e71774. doi:10.7554/eLife.71774
5. Macdonald A, Baker CC, To I, Lee JA, Halchenko YO. STAMPED principles for reproducible research objects. [venue/preprint and year to fill in]

## Open for co-authors

- Scale wording: the sweeps are one job per dataset; the text says so, check it doesn't overclaim elsewhere.
- "over a thousand public BIDS datasets": check the current OpenNeuro count.
- Re-computability: we claim recorded and re-executable in place only; is a `datalad rerun` demonstrated by the deadline, so Results can say so?
- References: FAIRly big (Wagner AS, et al. Sci Data. 2022;9:80) was swapped out for STAMPED to stay at five; con-duct has no reference slot.
- FreeSurfer 8 version: the app config is `FreeSurfer-8.2.0`; confirm the container really runs 8.2.0.
- Opt in to the Software Demo Oral Session and the Open Science SIG Reproducibility Challenge?
- Categories and keywords: see the planned answers in the tracking doc.
