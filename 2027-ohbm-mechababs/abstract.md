# OHBM 2027 abstract (strawman)

Deadline Monday 2026-12-14, 11:59 pm EST.
Limits: the four sections plus figure captions total at most 650 words; title up to 150 characters, plain text, title case; up to 2 figures; up to 5 references, AMA style.
Count: the body is `awk '/^## Introduction/{f=1;next} /^## Figures/{f=0} f && !/^## /' abstract.md | wc -w`, plus the caption lines (`grep '^Caption' abstract.md | sed 's/^Caption: //' | wc -w`).
Framing (Yarik's review, con/talks#39): the whole effort, not only mechababs. Spine: consensus / components / derivatives (people → parts → product), with STAMPED and reuse woven through. Covers all ten of his topics first; trims later. The abstract claims only what is done by the deadline; the poster shows what lands by June.

## Title

Scaling Reproducible Preprocessing of OpenNeuro MRI Datasets

## Authors

Austin Macdonald, Yaroslav O. Halchenko; further co-authors after Yarik's review.
Presenting author Austin Macdonald

## Introduction

OpenNeuro hosts 1,969 public datasets (December 2026),^1 and for its MRI datasets several groups already produce derivatives, each with its own tools, options and way of recording provenance.
A researcher combining derivatives across producers has to reconcile those differences dataset by dataset.
In collaboration with the OpenNeuro community, we set out to find a generally useful set of options for producing preprocessing derivatives archive-wide, while following the guidelines of the STAMPED principles:^2 Self-contained, Tracked, Actionable, Modular, Portable, Ephemeral and Distributable.
Our pipeline is assembled from modular, reusable components, and actively improves the upstream projects we build on.

## Methods

**Consensus.** The options for each BIDS App (MRIQC, fMRIPrep, FreeSurfer 8) were determined as a community effort, in open discussion among OpenNeuro derivative producers, which also settled on a staged sweep: FreeSurfer 8 first, then fMRIPrep.

**Components.** Each part below is usable on its own, and fixes found while using it go to its upstream project rather than staying local.

*Layout.* The raw data and each derivative are kept as separate DataLad^3 datasets, bundled together in a BIDS study (`DatasetType: "study"`, added in BIDS 1.10.1).
The studies are members of one superstudy, OpenNeuroStudies, which links raw data to its derivatives across the archive.

*Execution.* BABS^4 runs one containerized BIDS App over one dataset on an HPC cluster, as one parallel job per subject or session, following the FAIRly big pattern:^5 each job runs in an ephemeral environment, executing the app's container inside a `datalad run`, which records machine-actionable provenance in the derivative's commit history.

*Orchestration.* mechababs began as an assistant for running BABS over many datasets and grew into an orchestrator of "campaigns": a BIDS App pipeline × a cluster configuration × many studies.
A pipeline is a set of configurations, one per BIDS App and its options; a stage may depend on another, whose derivative BABS feeds it as input.
Site-specific settings are kept in the cluster configuration, so that a pipeline can move between clusters.
The campaign, including a lock file that pins the orchestration environment, is committed inside the study.
A level-triggered reconciler advances each dataset × app pair through initialize, submit and merge, so an interrupted campaign resumes where it stands, and a failure stops only its own dataset, which can be repaired and rerun.

*Tooling.* Container images come from ReproNim/containers, a versioned DataLad collection of BIDS Apps, which we tuned and updated for this work; the exact container version is recorded automatically in the `datalad run` provenance.
con-duct wraps every job, recording its command, exit status, and memory and CPU use over time, so users, and later reproducers, can size resource requests.
reproseed pins CPU-dependent numerical behavior, a step toward byte-identical results across machines.

## Results

**Derivatives.** Every pipeline stage yields a self-contained derivative, designed to carry its full provenance and be re-executable (Figure 2).
Each derivative carries the `datalad run` record, container, composed configuration and con-duct record of every job; the study carries the campaign and a `datalad run` record of each initialize and merge (Figure 1).
In STAMPED terms the study is Self-contained, Tracked by git and git-annex, Actionable through its run records, Modular (one derivative per app and dataset), Portable across clusters (a reproducer supplies only their own FreeSurfer license), Ephemeral in execution, and Distributable from DataLad repositories.

**Sweeps.** mechababs has run end to end on multiple clusters, and has run three BIDS Apps on real data.
A four-stage pipeline (MRIQC, then fMRIPrep anatomical, minimal and full) completed end to end on one dataset.
Breadth sweeps ran fMRIPrep `--level full` on one subject from each of 27 chosen OpenNeuro datasets (25 merged) and FreeSurfer 8 on one subject or session from each of 31 (27 merged), each failure traced to a cause and reported upstream.

**Size, the open problem.** The 25 single-subject fMRIPrep `full` derivatives total 478 GiB (median 18 GiB per subject), 78% of it template-space BOLD, so the community is weighing what to store and what to regenerate on demand.
In a first test (one run), fMRIPrep regenerated that template-space BOLD byte-identically from the run's own recorded configuration; bit-identical re-execution in general is not yet established.

## Conclusions

Scaling preprocessing across an archive takes collaboration and consensus building, and structuring outputs for transparent provenance and reproducibility, before it takes compute.
Holding the whole effort to STAMPED, and building it from reusable components improved upstream, keeps every derivative traceable to the command, container and options that produced it.
Next is scaling up the compute: FreeSurfer 8 → fMRIPrep over whole datasets.

## Figures

**Figure 1 (proposed, per Yarik): the effort from OpenNeuroStudies down.**
Reuse and tune the STAMPED artwork from ReproNim/containers-artwork (`repronim-containers-stamped_tuned`) to show OpenNeuroStudies → BIDS study → derivative, and the components at each level.
Caption: OpenNeuroStudies holds one BIDS study per OpenNeuro dataset; each study holds the raw data, its derivatives (DataLad datasets) and the campaign that made them. mechababs records orchestration in the study; BABS records each containerized job inside the derivative.

**Figure 2 (proposed): anatomy of a derivative.**
Caption: One FreeSurfer 8 output traced through its job's run record to the command, container, configuration and lock that produced it.

Earlier option (Austin 2026-12-10), likely superseded by Yarik's Figure 1: merge the two file trees into one figure and use the second for an "ecosystem → BIDS study" diagram.

## References

Numbered in order of first citation, as AMA requires.

1. Markiewicz CJ, et al. The OpenNeuro resource for sharing of neuroscience data. eLife. 2021;10:e71774. doi:10.7554/eLife.71774
2. Macdonald A, Baker CC, To I, Lee JA, Halchenko YO. STAMPED principles for reproducible research objects. [preprint; fill in server and year] (Yarik: a preprint is fine for now.)
3. Halchenko YO, et al. DataLad: distributed system for joint management of code, data, and their relationship. J Open Source Softw. 2021;6(63):3262. doi:10.21105/joss.03262
4. Zhao C, et al. BABS: BIDS App Bootstrap. Imaging Neurosci. 2024. doi:10.1162/imag_a_00074 [verify]
5. Wagner AS, et al. FAIRly big: a framework for computationally reproducible processing of large-scale data. Sci Data. 2022;9:80. doi:10.1038/s41597-022-01163-2

## Open for co-authors

- Length: well over 650 while all ten topics are in; trim after the next read.
- OpenNeuro count "1,969 public datasets" is from the https://openneuro.org front page, read December 2026.
- Size numbers (478 GiB, median 18 GiB, 78% template-space BOLD) and the one-run byte-identical regeneration are from the c6 records and the resampling-cost tests; check the wording claims no more than n = 1.
- reproseed: confirm the one-line description, and whether "a step toward" is the right strength since our runs do not use it yet.
- ReproNim/containers "tuned and updated for this work": name what changed, if a co-author asks.
- "The community settled on a staged sweep": the 2026-11-11 OpenNeuro meeting; confirm that reads fairly to the people who were there.
- Upstream contributions are counted in the tracking doc for the poster, not here.
- SimBIDS: count it as a fourth BIDS App, and mention the end-to-end tests? Not in the text yet.
- Re-computability: we claim recorded and re-executable in place only; is a `datalad rerun` demonstrated by the deadline, so Results can say so?
- References: fMRIPrep dropped to keep FAIRly big and STAMPED within five; it stays named in the text. con-duct, reproseed and ReproNim/containers have no reference slot.
- FreeSurfer 8 version: the app config is `FreeSurfer-8.2.0`; confirm the container really runs 8.2.0.
- Categories and keywords: see the planned answers in the tracking doc.
