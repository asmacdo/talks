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
With the OpenNeuro community, we set out to agree on generally useful options and produce preprocessing derivatives archive-wide, following the STAMPED principles:^2 Self-contained, Tracked, Actionable, Modular, Portable, Ephemeral and Distributable.
Our pipeline is assembled from modular, reusable components, and actively improves the upstream projects we build on.

## Methods

**Consensus.** The options for each BIDS App (MRIQC, fMRIPrep, FreeSurfer 8) were determined as a community effort, in open discussion among OpenNeuro derivative producers.

**Components.** *Layout.* The raw data and each derivative are kept as separate DataLad^3 datasets, bundled together in a BIDS study (`DatasetType: "study"`, added in BIDS 1.10.1).
OpenNeuroStudies gathers these studies across the archive.

*Execution.* BABS^4 runs one containerized BIDS App over one dataset as one ephemeral job per subject or session, following the FAIRly big pattern:^5 each job is a `datalad run`, recording the command, inputs and container in the derivative's history (Figure 1A).

*Orchestration.* mechababs runs one BABS run per study × pipeline stage, from one set of app configurations; a stage may depend on another, whose derivative BABS feeds it as input (Figure 1B).
Site-specific settings stay in a separate cluster configuration, so a pipeline can move between clusters.
mechababs applies the same principles one level up: each orchestration step is a `datalad run` in the study, with its configurations and pinned software environment.

*Tooling.* Container images come from ReproNim/containers, a versioned DataLad collection of BIDS Apps, which we tuned and updated for this work.
con-duct wraps every job, recording its resource use over time so reproducers can size their requests (Figure 2).
reproseed pins CPU-dependent numerical behavior, a step toward byte-identical results across machines.

## Results

**Derivatives.** Every pipeline stage yields a self-contained derivative, designed to carry its full provenance and be re-executable: each job's run record, container, configuration and con-duct record, while the study records the campaign (Figure 2).
In STAMPED terms the study is Self-contained, Tracked by git and git-annex, Actionable through its run records, Modular (one derivative per app and dataset), Portable across clusters (a reproducer supplies only their own FreeSurfer license), Ephemeral in execution, and Distributable from DataLad repositories.

**Sweeps.** mechababs has run on multiple clusters, with three BIDS Apps on real data.
A four-stage pipeline (MRIQC, then fMRIPrep anatomical, minimal and full) completed end to end on one dataset.
Breadth sweeps ran fMRIPrep `--level full` on one subject from each of 27 chosen OpenNeuro datasets (25 merged) and FreeSurfer 8 on one subject or session from each of 31 (27 merged), each failure traced to a cause and reported upstream.

**Size.** The 25 single-subject fMRIPrep `full` derivatives total 478 GiB (median 18 GiB per subject), 78% of it template-space BOLD.
fMRIPrep's `minimal` and `resampling` levels aim to store only what cannot be regenerated, but do not yet cover everything users need; improving them upstream would let these outputs be regenerated, not stored.

## Conclusions

Scaling preprocessing across an archive takes collaboration and consensus building, and structuring outputs for transparent provenance and reproducibility, before it takes compute.
Following STAMPED across the whole effort, with reusable components improved upstream, keeps every derivative traceable to the command, container and options that produced it.
Next is scaling up the compute: FreeSurfer 8 → fMRIPrep over whole datasets.

## Figures

**Figure 1 (draft): BABS and mechababs, the nested levels of execution.**

![Figure 1 draft: BABS, one dataset x one app; mechababs, many studies x one pipeline](figures/fig1.png)

Generated by `figures/make_fig1.py`. Part B shows MRIQC → fMRIPrep, the chain run so far (FreeSurfer 8 → fMRIPrep is the planned sweep). The dashed return arrow marks derivatives not yet published back to OpenNeuro.
Caption: (A) BABS: one ephemeral job per subject or session, each a datalad run of the app's container wrapped by con-duct, merged into one derivative. (B) mechababs: one BABS run per study × stage from one agreed pipeline, yielding comparable derivatives; dashed: not yet published.

**Figure 2 (draft): a BIDS study and one derivative it gained.**

![Figure 2 draft: a BIDS study and its derivative](figures/fig2.png)

Generated by `figures/make_fig2.py` from the real c8 trees (hub `asmacdo/study-ds000001-c8`, `asmacdo/ds000001-FreeSurfer-8.2.0-c8`), trimmed: the FreeSurfer subjects-dir leftovers (`fsaverage/`, `*.EC_average/`) and the job zip are left out.
Caption: A BIDS study (left), the FreeSurfer 8 derivative our sweep added to it (middle), and one job's con-duct record (right). Gray bands are DataLad subdatasets.

## References

Numbered in order of first citation, as AMA requires.

1. Markiewicz CJ, et al. The OpenNeuro resource for sharing of neuroscience data. eLife. 2021;10:e71774. doi:10.7554/eLife.71774
2. Macdonald A, Baker CC, To I, Halchenko YO. STAMPED principles for reproducible research objects. MetaArXiv. Preprint posted online May 26, 2026. doi:10.31222/osf.io/f3h82_v1
3. Halchenko YO, et al. DataLad: distributed system for joint management of code, data, and their relationship. J Open Source Softw. 2021;6(63):3262. doi:10.21105/joss.03262
4. Zhao C, et al. BABS: BIDS App Bootstrap. Imaging Neurosci. 2024. doi:10.1162/imag_a_00074 [verify]
5. Wagner AS, et al. FAIRly big: a framework for computationally reproducible processing of large-scale data. Sci Data. 2022;9:80. doi:10.1038/s41597-022-01163-2

## Open for co-authors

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
