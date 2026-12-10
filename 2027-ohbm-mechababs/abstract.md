# OHBM 2027 abstract (strawman)

Deadline Monday 2026-12-14, 11:59 pm EST.
Limits: the four sections plus figure captions total at most 650 words; title up to 150 characters, plain text, title case; up to 2 figures; up to 5 references, AMA style.
Count: the body is `awk '/^## Introduction/{f=1;next} /^## Figures/{f=0} f && !/^## /' abstract.md | wc -w`, plus the caption lines (`grep '^Caption' abstract.md | sed 's/^Caption: //' | wc -w`).
Framing: a software demonstration ("the software itself may be the result"), with the sweeps as evidence that it works; the abstract claims only what is done by the deadline, and the poster shows what lands by June.

## Title

mechababs: Reproducible Pipelines of Arbitrary BIDS Apps at Scale

## Authors

Austin Macdonald, Yaroslav O. Halchenko; further co-authors after Yarik's review.
Presenting author Austin Macdonald

## Introduction

OpenNeuro hosts 1,969 public datasets (December 2026),^1 and for its MRI datasets several groups already produce derivatives, each with its own tools, options and way of recording provenance.
A researcher combining derivatives across producers has to reconcile those differences dataset by dataset.
In collaboration with the OpenNeuro community, we set out to agree on shared options and run them archive-wide, as pipelines of whichever BIDS Apps a derivative needs, producing research objects that are consistent across the archive and follow the STAMPED principles:^2 Self-contained, Tracked, Actionable, Modular, Portable, Ephemeral and Distributable.

## Methods

**Layout: the BIDS study.** Each OpenNeuro dataset is wrapped in a BIDS study (`DatasetType: "study"`, BIDS 1.10.1): the raw dataset sits under `sourcedata/`, and each derivative is a DataLad^3 dataset under `derivatives/`.

**Decisions.** The agreed options for each app are recorded with their rationale in a public opinions repository (github.com/OpenNeuroDerivatives/fmriprepDerivatives).

**Execution.** BABS^4 runs one containerized BIDS App over one dataset on an HPC cluster, as one parallel job per subject or session, following the FAIRly big pattern:^5 each job clones its inputs into throwaway scratch, runs the container, and records the run with `datalad run` inside the derivative.

**Pipelines.** mechababs, which we developed on top of BABS, runs a campaign: a BIDS App pipeline × a cluster configuration × many studies.
A pipeline is a set of configurations, one per containerized BIDS App and its options; a stage may depend on another, whose derivative BABS feeds it as input.
Site-specific settings are kept in the cluster configuration, so that a pipeline can move between clusters.
The campaign, including a lock file that pins the orchestration environment, is committed inside the study.
A level-triggered reconciler advances each dataset × app pair across the various steps (initialize, submit, merge), so an interrupted campaign resumes where it stands, and a failure stops only its own dataset, which can be repaired and rerun.

**Records.** con-duct wraps every job, recording its command, exit status, and memory and CPU use over time, so users, and later reproducers, can size resource requests.

## Results

Every pipeline stage yields a self-contained derivative, designed to carry its full provenance and be re-executable (Figure 2).
Each derivative carries the `datalad run` record, container, composed configuration and con-duct record of every job; the study carries the campaign and a `datalad run` record of each initialize and merge (Figure 1).
In STAMPED terms the study is Self-contained, Tracked by git and git-annex, Actionable through its run records, Modular (one derivative per app and dataset), Portable across clusters (a reproducer supplies only their own FreeSurfer license), Ephemeral in execution, and Distributable from DataLad repositories.

As evidence, mechababs has run end to end on multiple clusters, and has run three BIDS Apps on real data (MRIQC, fMRIPrep, FreeSurfer 8).
A four-stage pipeline (MRIQC, then fMRIPrep anatomical, minimal and full) completed end to end on one dataset.
Breadth sweeps on the Unity cluster ran fMRIPrep `--level full` on one subject from each of 27 chosen OpenNeuro datasets (25 merged) and FreeSurfer 8 on one subject or session from each of 31 (27 merged), each failure traced to a cause and reported upstream.
The jobs' own records give FreeSurfer 8 a median of about 1.5 h on 2 CPUs and about 1.9 GB of output per job.

## Conclusions

Processing an archive is less a compute problem than a bookkeeping one.
Separating decisions (an opinions repository), layout (BIDS studies) and execution (BABS, mechababs, DataLad, con-duct) lets each evolve on its own.
Each BIDS App is a configuration file. The sweeps now continue as a FreeSurfer 8 → fMRIPrep pipeline over whole datasets.
All software and configurations are open source.

## Figures

Current plan (two figures, both file trees):

**Figure 1 (proposed): layout and the two record homes.**
Caption: A BIDS study holds raw data, derivatives (DataLad datasets) and the campaign. mechababs records orchestration (initialize, merge) in the study; BABS records each containerized job inside the derivative.

**Figure 2 (proposed): anatomy of a derivative.**
Caption: One FreeSurfer 8 output traced through its job's run record to the command, container, configuration and lock that produced it.

Option to try before committing (Austin 2026-12-10): merge the two trees into one figure (the layout, with one derivative opened up to its records), freeing the second figure for a non-tree "ecosystem" diagram: how the projects and principles combine to produce a BIDS study, roughly BIDS + DataLad + BABS + mechababs + con-duct, shaped by STAMPED and FAIRly big → a BIDS study. Unsure how it looks or whether it earns its space.

## References

Numbered in order of first citation, as AMA requires.

1. Markiewicz CJ, et al. The OpenNeuro resource for sharing of neuroscience data. eLife. 2021;10:e71774. doi:10.7554/eLife.71774
2. Macdonald A, Baker CC, To I, Lee JA, Halchenko YO. STAMPED principles for reproducible research objects. [venue/preprint and year to fill in]
3. Halchenko YO, et al. DataLad: distributed system for joint management of code, data, and their relationship. J Open Source Softw. 2021;6(63):3262. doi:10.21105/joss.03262
4. Zhao C, et al. BABS: BIDS App Bootstrap. Imaging Neurosci. 2024. doi:10.1162/imag_a_00074 [verify]
5. Wagner AS, et al. FAIRly big: a framework for computationally reproducible processing of large-scale data. Sci Data. 2022;9:80. doi:10.1038/s41597-022-01163-2

## Open for co-authors

- Length: 648 of 650 by `wc`; the form's own counter may differ, so trim after Yarik's read on direction.
- OpenNeuro count "1,969 public datasets" is from the https://openneuro.org front page, read December 2026.

- Title: angle is "pipelines of any BIDS Apps" (Austin 2026-12-09); fMRIPrep and FreeSurfer named in the text, never as references.
- SimBIDS: count it as a fourth BIDS App, and mention the end-to-end tests (simulated app on a containerized SLURM cluster)? Not in the text yet.

- Scale wording: the sweeps are one job per dataset; the text says so, check it doesn't overclaim elsewhere.
- Re-computability: we claim recorded and re-executable in place only; is a `datalad rerun` demonstrated by the deadline, so Results can say so?
- References: fMRIPrep (Esteban O, et al. Nat Methods. 2019;16:111-116) dropped to keep FAIRly big and STAMPED within five; it stays named in the text. con-duct has no reference slot.
- FreeSurfer 8 version: the app config is `FreeSurfer-8.2.0`; confirm the container really runs 8.2.0.
- Opt in to the Software Demo Oral Session and the Open Science SIG Reproducibility Challenge?
- Categories and keywords: see the planned answers in the tracking doc.
