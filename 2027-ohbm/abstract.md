# OHBM 2027 abstract (strawman)

Deadline Monday 2026-12-14, 11:59 pm EST.
Limits: the four sections plus figure captions total at most 650 words; title up to 150 characters, plain text; up to 2 figures; up to 5 references, AMA style.
Count: the body is `awk '/^## Introduction/{f=1;next} /^## Figures/{f=0} f && !/^## /' abstract.md | wc -w`, plus the caption lines (`grep '^Caption' abstract.md | sed 's/^Caption: //' | wc -w`); 629 as of the strawman.

## Title

Reproducible derivatives for OpenNeuro: running BIDS Apps across hundreds of studies with BABS, mechababs and DataLad

## Authors

TBD: Austin Macdonald, Yaroslav O. Halchenko, and the OpenNeuro derivatives group (to be invited).
Presenting author TBD.

## Introduction

OpenNeuro hosts over a thousand public BIDS datasets, but few carry processed derivatives, and those that exist were made with differing tools, versions and options.
A researcher reusing them cannot tell how they were produced, or recompute them.
Producing derivatives for the whole archive asks three things of a workflow: agreement on how each app should be run, execution that survives the variety of real datasets, and outputs that record exactly how they were made.
We describe the system we built to meet these, and what it produced on its first sweeps over OpenNeuro.

## Methods

**Decisions.** Options for each app (version, output spaces, processing level, slice timing, susceptibility distortion correction) are agreed in an open forum of OpenNeuro derivative producers and recorded with their rationale in a public opinions repository, so each choice can be cited and revisited.

**Layout.** Each OpenNeuro dataset is wrapped in a BIDS study (OpenNeuroStudies): the raw dataset sits under `sourcedata/`, and each derivative is a DataLad dataset under `derivatives/`, created in its final home and never moved.

**Execution.** BABS [1] runs one BIDS App over one dataset on an HPC cluster following the FAIRly big pattern [2]: each job clones the inputs, runs the containerized app, and records it with `datalad run`.
mechababs, which we developed on top of BABS, runs a campaign: app configurations × a cluster configuration × many studies, with mechababs and BABS pinned together in a lock file committed inside the study.
A level-triggered reconciler advances each (dataset × app) cell by one step per pass (initialize, submit, merge), re-reading job state from BABS each time, so an interrupted campaign resumes where it stands.
Failures stop the cell for a human decision and leave the rest running.
Every step is recorded with DataLad [3], so a study's history holds the exact command behind each derivative, and the jobs carry con-duct resource records.

**Sweeps.** On the Unity cluster we ran fMRIPrep 25.2.5 [4] at `--level full` over 27 OpenNeuro datasets, and FreeSurfer 8.2.0 over 31, one subject (or session) per dataset as a breadth test.

## Results

fMRIPrep: 25 of 27 datasets completed and were merged.
FreeSurfer 8: 27 of 31 completed (median ~1.5 h on 2 CPUs, 48 GB, ~1.9 GB output per job).
Every failure was traced to a cause and filed where it can be fixed:
dataset metadata (a slice-encoding direction fMRIPrep cannot apply), dataset content (annexed files never published to OpenNeuro's public storage; an INT64 T2w image), tool faults (a FreeSurfer 8 topology-fixing stall on one MP2RAGE dataset; a FreeSurfer 7 buffer overflow triggered by long scratch paths, reproduced and reported upstream), and scale (a 60-run subject exceeding walltime).
Earlier sweeps surfaced a BABS fault in staging BIDS-inherited metadata that failed six datasets; it was fixed upstream.
Each derivative carries its full provenance: the `datalad run` record of every job, the container, the composed configuration and the environment lock.
The completed derivatives were transferred to a second site directly from the cluster's storage, without re-running anything. [TODO: whether to also claim a `datalad rerun` demonstrated by the deadline.]

## Conclusions

Processing an entire archive is less a compute problem than a bookkeeping one: agreeing on options, surviving heterogeneous data, and keeping a record that outlives the run.
Separating the decisions (an opinions repository), the layout (BIDS studies) and the execution (BABS + mechababs + DataLad) lets each evolve independently, and makes a derivative something a reader can trace to the exact command, container and options that produced it.
All software and configurations are open source.

## Figures

**Figure 1 (proposed): layout and provenance.**
Caption: A study holds raw data and its derivatives as DataLad datasets. mechababs records orchestration (initialize, merge) in the study; BABS records each containerized job inside the derivative.

**Figure 2 (proposed): sweep outcomes.**
Caption: Outcome per dataset for fMRIPrep and FreeSurfer 8, colored by result: merged, or failed by cause (metadata, content, tool, scale).

## References

1. Zhao C, et al. BABS: BIDS App Bootstrap. Imaging Neurosci. 2024. doi:10.1162/imag_a_00074 [verify]
2. Wagner AS, et al. FAIRly big: a framework for computationally reproducible processing of large-scale data. Sci Data. 2022;9:80. doi:10.1038/s41597-022-01163-2
3. Halchenko YO, et al. DataLad: distributed system for joint management of code, data, and their relationship. J Open Source Softw. 2021;6(63):3262. doi:10.21105/joss.03262
4. Esteban O, et al. fMRIPrep: a robust preprocessing pipeline for functional MRI. Nat Methods. 2019;16:111-116. doi:10.1038/s41592-018-0235-4
5. Markiewicz CJ, et al. The OpenNeuro resource for sharing of neuroscience data. eLife. 2021;10:e71774. doi:10.7554/eLife.71774

## Open for co-authors

- Framing: are the sweep outcomes (Results) enough as "completed work", or should the software itself carry the results? To discuss at the mechababs meeting 2026-12-08.
- Scale wording: the sweeps are one job per dataset. The title says "hundreds of studies" as the aim; check it doesn't read as a claim.
- "over a thousand public BIDS datasets": check the current OpenNeuro count.
- Re-computability: claim recorded-and-re-executable in place only; cross-site portability still has open gaps (absolute bind paths).
- Opt in to the Software Demo Oral Session and the Open Science SIG Reproducibility Challenge?
- Swap a reference for the STAMPED principles paper?
- Categories and keywords: need the form's list.
