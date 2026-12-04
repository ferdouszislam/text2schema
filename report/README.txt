CMPUT 664 final report template

Write at most four pages, excluding references and the division of labor note.
The title, figures, tables, and any appendices count toward the four-page limit.
Use the four main sections in report.tex: Introduction, Technical Approach,
Evaluation, and Related Work.
The technical section may be renamed to suit your project. After Related Work,
include a short Division of Labor note describing each member's specific
contributions and identifying shared work where appropriate. This note does
not count toward the four-page limit. Place references after the note.

Replace the title, author names, guidance text, and example reference with your
own content. Add or remove author blocks to match your team. A separate abstract
is not required. Keep the class options, font sizes, margins, and spacing.

This template uses the single-column PACMPL layout with ACM publication
metadata disabled for a course report:

  \documentclass[acmsmall,screen,nonacm]{acmart}

Format source: https://www.sigplan.org/Resources/Author/

Software artifact submission
----------------------------
Submit a software artifact alongside the report by the same deadline. Include
the source code, proof files, scripts, configuration, and inputs needed to run
the project and reproduce its main results, as applicable.

At the artifact root, include a README.md with prerequisites and tool versions;
exact Unix/Linux setup, build, run, proof-checking, and result-reproduction
commands as applicable; required data and how to obtain it; expected outputs;
and approximate running times and resource requirements. Explain how the
artifact's contents relate to the report, and test the instructions in a clean
environment before submitting.

Docker is acceptable. If used, include the Dockerfile and supporting
configuration, plus exact commands to build the image and run the artifact.
Keep these instructions in the artifact README; they need not be repeated in
the report.

Overleaf
--------
Create a new project using Upload Project and select final-report-template.zip.
Use report.tex as the main document and pdfLaTeX as the compiler.

Local compilation
-----------------
Install a current TeX Live or MiKTeX distribution with the acmart package
(including ACM-Reference-Format.bst), then run from this directory:

  latexmk -pdf report.tex

Without latexmk, run:

  pdflatex report.tex
  bibtex report
  pdflatex report.tex
  pdflatex report.tex

The output is report.pdf. The template starts the division of labor note and
references on a new page so you can check that the main report ends by page 4.
Check the final PDF for readable figures, resolved citations, and text that
fits within the margins.

Files
-----
report.tex       Editable report template
references.bib   Example BibTeX entry
README.txt       These instructions

For the deadline and complete report instructions, see the Final Project Guide
on the course website.
