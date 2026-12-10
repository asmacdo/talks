# OHBM 2027 abstract (strawman)

Deadline Monday 2026-12-14, 11:59 pm EST.
Limits: the four sections plus figure captions total at most 650 words; title up to 150 characters, plain text, title case; up to 2 figures; up to 5 references, AMA style.
Count: the body is `awk '/^## Introduction/{f=1;next} /^## Figures/{f=0} f && !/^## /' abstract.md | wc -w`, plus the caption lines (`grep '^Caption' abstract.md | sed 's/^Caption: //' | wc -w`).
Framing (Yarik's review, con/talks#39): the whole effort, not only mechababs. Spine: consensus / components / derivatives (people → parts → product), with STAMPED and reuse woven through. Covers all ten of his topics first; trims later. The abstract claims only what is done by the deadline; the poster shows what lands by June.

## Title

From Consensus to Derivatives: Reproducible Preprocessing of OpenNeuro at Scale

## Authors

Austin Macdonald, Yaroslav O. Halchenko; further co-authors after Yarik's review.
Presenting author Austin Macdonald

## Introduction

OpenNeuro hosts 1,969 public datasets (December 2026),^1 and for its MRI datasets several groups already produce derivatives, each with its own tools, options and way of recording provenance.
A researcher combining derivatives across producers has to reconcile those differences dataset by dataset.
In collaboration with the OpenNeuro community, we set out to find a generally useful set of options for producing preprocessing derivatives archive-wide, while following the guidelines of the STAMPED principles:^2 Self-contained, Tracked, Actionable, Modular, Portable, Ephemeral and Distributable.
Our pipeline is assembled from modular, reusable components, and actively improves the upstream projects we build on.

## Methods

**Consensus.** The options for each BIDS App (MRIQC, fMRIPrep, FreeSurfer 8) were determined as a community effort, in open discussion among OpenNeuro derivative producers.

**Components.** Each component is responsible for its own scope; rather than building one monolith, we improved existing projects and built only the missing orchestration layer.

*Layout.* The raw data and each derivative are kept as separate DataLad^3 datasets, bundled together in a BIDS study (`DatasetType: "study"`, added in BIDS 1.10.1).
The studies are members of one superstudy, OpenNeuroStudies, which links raw data to its derivatives across the archive.

*Execution.* BABS^4 runs one containerized BIDS App over one dataset on an HPC cluster, as parallel jobs, one per subject or session, following the FAIRly big pattern:^5 each job runs in an ephemeral environment, executing the app's container inside a `datalad run`, which records machine-actionable provenance of all components and the exact actions taken in the derivative's commit history.

*Orchestration.* mechababs runs BABS across many studies as a campaign: a pipeline of BIDS App configurations × a cluster configuration × many studies.
A stage may depend on another, whose derivative BABS feeds it as input, and site-specific settings stay in the cluster configuration, so that a pipeline can move between clusters.
mechababs applies the same principles one level up: each orchestration step is recorded with `datalad run` in the study, together with its configurations and pinned software environment, and an interrupted campaign resumes where it stands.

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

**Size.** The 25 single-subject fMRIPrep `full` derivatives total 478 GiB (median 18 GiB per subject), 78% of it template-space BOLD.
fMRIPrep's `minimal` and `resampling` levels aim to keep only what cannot easily be regenerated, but do not yet produce everything users need, so we run `full`; improving those levels upstream would let the large outputs be regenerated rather than stored.

## Conclusions

Scaling preprocessing across an archive takes collaboration and consensus building, and structuring outputs for transparent provenance and reproducibility, before it takes compute.
Following the STAMPED guidelines across the whole effort, and building it from reusable components improved upstream, keeps every derivative traceable to the command, container and options that produced it.
Next is scaling up the compute: FreeSurfer 8 → fMRIPrep over whole datasets.

## Figures

**Figure 1 (draft, per Yarik): the effort from OpenNeuroStudies down.**

![Figure 1 draft: STAMPED artwork, untuned](figures/fig1.png)

Draft is `figures/artwork/noyoda.svg` as-is (ReproNim/containers-artwork@eae4ec52, `repronim-containers-stamped_tuned`; the other six panels sit beside it). To tune: its layout panel shows `rawbids/` + `analysis-A/`, ours is a BIDS study with `sourcedata/` + `derivatives/`; add OpenNeuroStudies at the top and BABS/mechababs at the derivative level.
Caption: OpenNeuroStudies holds one BIDS study per OpenNeuro dataset; each study holds the raw data, its derivatives (DataLad datasets) and the campaign that made them. mechababs records orchestration in the study; BABS records each containerized job inside the derivative.

**Figure 2 (draft): a BIDS study and one derivative it gained.**

![Figure 2 draft: a BIDS study and its derivative](figures/fig2.png)

Generated by `figures/make_fig2.py` from the real c8 trees (hub `asmacdo/study-ds000001-c8`, `asmacdo/ds000001-FreeSurfer-8.2.0-c8`), trimmed: the FreeSurfer subjects-dir leftovers (`fsaverage/`, `*.EC_average/`) and the job zip are left out.
Caption: A BIDS study (left) and the FreeSurfer 8 derivative our sweep added to it (right). Gray bands are DataLad subdatasets. The study records the campaign; the derivative records each job.

Earlier option (Austin 2026-12-10), likely superseded by Yarik's Figure 1: merge the two file trees into one figure and use the second for an "ecosystem → BIDS study" diagram.

## References

Numbered in order of first citation, as AMA requires.

1. Markiewicz CJ, et al. The OpenNeuro resource for sharing of neuroscience data. eLife. 2021;10:e71774. doi:10.7554/eLife.71774
2. Macdonald A, Baker CC, To I, Halchenko YO. STAMPED principles for reproducible research objects. MetaArXiv. Preprint posted online May 26, 2026. doi:10.31222/osf.io/f3h82_v1
3. Halchenko YO, et al. DataLad: distributed system for joint management of code, data, and their relationship. J Open Source Softw. 2021;6(63):3262. doi:10.21105/joss.03262
4. Zhao C, et al. BABS: BIDS App Bootstrap. Imaging Neurosci. 2024. doi:10.1162/imag_a_00074 [verify]
5. Wagner AS, et al. FAIRly big: a framework for computationally reproducible processing of large-scale data. Sci Data. 2022;9:80. doi:10.1038/s41597-022-01163-2

## Open for co-authors

- Length: well over 650 while all ten topics are in; trim after the next read.
- OpenNeuro count "1,969 public datasets" is from the https://openneuro.org front page, read December 2026.
- Size numbers (478 GiB, median 18 GiB, 78% template-space BOLD) are from the c6 records. The one-run byte-identical regeneration test is cut (talking point, not abstract); leaving it out claims nothing.
- reproseed: confirm the one-line description, and whether "a step toward" is the right strength since our runs do not use it yet.
- ReproNim/containers "tuned and updated for this work": name what changed, if a co-author asks.
- Upstream contributions are counted in the tracking doc for the poster, not here.
- SimBIDS: count it as a fourth BIDS App, and mention the end-to-end tests? Not in the text yet.
- Re-computability: we claim recorded and re-executable in place only; is a `datalad rerun` demonstrated by the deadline, so Results can say so?
- References: fMRIPrep dropped to keep FAIRly big and STAMPED within five; it stays named in the text. con-duct, reproseed and ReproNim/containers have no reference slot.
- FreeSurfer 8 version: the app config is `FreeSurfer-8.2.0`; confirm the container really runs 8.2.0.
- Categories and keywords: see the planned answers in the tracking doc.
