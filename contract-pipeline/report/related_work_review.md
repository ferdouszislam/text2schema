# Related-work review (deep-research run wf_03a9606c-b50, 2026-12-01)

Verified claims only (3 independent votes each). Coverage gaps are listed under Caveats.

## Summary

The 23 verified claims cover only four of the eight requested themes: (a) LLM text-to-schema, (b) dependency theory, (d) SMT-based SQL checking, and part of (b) normalization via Bernstein. Nothing survived verification for FD discovery (c), translation validation or CompCert (e), LLM plus verifier loops (f), schema matching or LLM-as-judge (g), or Text-to-SQL (h). Recent LLM schema-design work has these sources. Text2Schema/RSchema (Wang et al., arXiv 2025) defines the task and the benchmark the project uses. SchemaBridge (Chakrabarti, Yang, Khan, Link, arXiv Nov 2026) finds foreign-key F1 of at most 0.27 from human requirements and shows text-similarity metrics miss constraint fidelity. SQUiD (Sadia et al., arXiv 2025/26) asks the LLM for 3NF only in its prompt and never checks it. ER-diagram generators (Siqueira et al. 2026; Divljan and Brdjanin, ER 2025 Companion) stop at conceptual models and use no formal checks. None of these verifies the output formally, which is the gap both of the project's pipelines fill. The theory side is classic and stable. Casanova, Fagin and Papadimitriou (PODS 1982 / JCSS 1984) showed IND implication is PSPACE-complete and that FDs plus INDs have no finite axiomatization, and that finite and unrestricted implication differ for them. Cosmadakis, Kanellakis and Vardi (JACM 1990) decide FDs plus unary INDs in linear time (unrestricted) and cubic time (finite). The project's exact checker should therefore use the finite, cubic procedure and is exact only for single-column FKs. Bernstein (TODS 1976) is the basis of the 3NF synthesis baseline. Among SMT-based SQL tools, Cosette (CIDR 2017) and VeriEQL (OOPSLA 2024) are the closest methodological precedents for bounded k-row Z3 checking with PK, FK and NOT NULL encoded. Both check whether two queries are equivalent, not whether DDL matches a contract.

## Findings

### Text2Schema (Wang, Li, Feng, Chen et al

- Claim: Text2Schema (Wang, Li, Feng, Chen et al.) defines natural-language-to-relational-schema as a new task. Text2SQL assumes the schema already exists, so it does not cover this task. The paper also introduces RSchema, which the authors call the first relational schema design benchmark: 381 requirement-schema pairs in 19 categories, drawn from SchemaPile DDL, LLM-assisted industry scenarios and web sources, and refined and cross-reviewed by database-group annotators with a final expert review. It is the benchmark and task framing our project builds on.
- Confidence: high; vote: 3-0 (both claims merged)
- Evidence: The abstract says Text2SQL work presupposes 'the database schema is pre-designed' and cites 'a benchmark containing 381 pairs'. Section 3.4 gives the 19 categories, and the annotation process is described in the paper. The paper is an arXiv preprint (v1 Mar 2025, v2 Oct 2025), and verifiers found no peer-reviewed venue. Note that a claim about the SchemaAgent multi-agent design and its checks (Armstrong-axiom closure, SQLite execution, no formal 3NF verification) was REFUTED 1-2. Do not describe SchemaAgent's internals from this research; read the paper directly.
- Sources: https://arxiv.org/abs/2503.23886

### SchemaBridge (Chakrabarti, Yang, Khan, Link; arXiv 2611

- Claim: SchemaBridge (Chakrabarti, Yang, Khan, Link; arXiv 2611.17044, Nov 2026) is a benchmark of 902 relational schemata, stratified by size and constraint complexity. It evaluates Text2Schema, Schema2Text and round-trip schema preservation across six open and proprietary LLMs. On human-written requirements, no model exceeds 0.27 referential-integrity (FK) F1, which the authors attribute to requirements under-specifying schemata. When the LLM writes a description it was prompted to make complete, round-trip FK F1 for GPT-5.4-mini rises from 0.228 to 0.909 while BLEU, ROUGE-L and BERTScore fall. This supports scoring with constraint-level metrics, as our constraint-equivalence metric does, rather than text-similarity metrics.
- Confidence: high; vote: 3-0 (three claims merged; the metric claim had medium-confidence verifier evidence)
- Evidence: The abstract quotes are 'stratified by size and constraint complexity', 'no model exceeding 0.27 referential integrity F1' and 'from 0.228 to 0.909'. The 0.228 to 0.909 result is the round-trip describe-then-recover setting, not human requirements. The abstract calls the benchmark 'SchemaBench', which looks like a typo for SchemaBridge. The paper is a fresh v1 preprint, and the metric conclusion rests on a single model and setting.
- Sources: https://arxiv.org/pdf/2611.17044, https://arxiv.org/abs/2611.17044

### SQUiD (Sadia, Yang, Xiao, Chen, Roy Chowdhury; arXiv 2505

- Claim: SQUiD (Sadia, Yang, Xiao, Chen, Roy Chowdhury; arXiv 2505.19025) is a neurosymbolic LLM pipeline with four stages: schema generation, value identification, table population and database materialization. It turns unstructured text into a populated relational database, so its scope is wider than schema-only text2schema. It asks for normalization only through prompt instructions ('normalization (3NF)', 'Remove partial dependencies (2NF)'). It does not extract FDs and does not check normal forms formally. Its schema metrics are PK, FK and entity coverage. Our Z3-verified 2NF/3NF, lossless-join and dependency-preservation pipeline targets exactly this gap.
- Confidence: high; vote: 3-0 (two claims merged)
- Evidence: The Figure 2 caption describes schema generation. The schema-generation prompt says 'Normalize the Schema: Ensure proper primary keys, foreign keys, and normalization (3NF).' The verifier searched the full HTML and found no FD extraction and no normal-form verification. The paper is a preprint (v2 Mar 2026). A later version could add checks.
- Sources: https://arxiv.org/abs/2505.19025

### LLM-generated conceptual (ER/UML) models break down as requirements grow more complex, and

- Claim: LLM-generated conceptual (ER/UML) models break down as requirements grow more complex, and current tools do not verify them formally. Siqueira, Nogueira, Farias, Campelo and Menezes (arXiv 2605.11986, 2026) tested 3 LLMs with 3 prompting strategies. They report reasonable results on simple scenarios and more inconsistencies, ambiguities and unrepresented constraints as complexity grows. Divljan and Brdjanin (ER 2025 Companion, CEUR-WS Vol-4099, Posters and Demos, pp. 343-347) present a prototype web tool. It does zero-shot prompting with a choice of Gemini-2.5-Flash, Llama-3-70b or Mistral-Large-2 and outputs a PlantUML class diagram. It produces no relational schema or DDL, leaves forward engineering as future work, and checks output only with rule-based post-processing. Both works stop before DDL and use no solver, which is where our pipelines differ.
- Confidence: high; vote: 3-0 (three claims merged)
- Evidence: Siqueira et al. write that LLMs are 'not sufficiently mature for reliable use in complex scenarios'. Divljan and Brdjanin write that the tool is 'currently able to perform the first step – automatic derivation of a CDM represented by a PlantUML class diagram'. A related claim, that Siqueira et al. conclude verification cost cancels out the productivity gain, was REFUTED 0-3 and must not be cited. Siqueira et al. is a small preprint study. Divljan and Brdjanin is a short demo paper.
- Sources: https://arxiv.org/abs/2605.11986, https://ceur-ws.org/Vol-4099/ER25_PAD_Divljan.pdf

### Avignone, Tierno, Fiori and Chiusano (Information 16(5):368, 2025, MDPI) study the reverse

- Claim: Avignone, Tierno, Fiori and Chiusano (Information 16(5):368, 2025, MDPI) study the reverse direction. LLMs (ChatGPT 3.5/4, Llama2, Gemini, Mistral 7B) describe a given ER schema in natural language, scored with F1, ROUGE and perplexity. The work is adjacent to ours, comparable to SchemaBridge's Schema2Text task, and is not a text-to-schema baseline.
- Confidence: medium; vote: 3-0
- Evidence: The title is 'Exploring Large Language Models' Ability to Describe Entity-Relationship Schema-Based Conceptual Data Models'. It is a peer-reviewed journal article and the only source for this finding.
- Sources: https://doi.org/10.3390/info16050368

### Casanova, Fagin and Papadimitriou (PODS 1982; JCSS 28(1):29-59, 1984) establish the core t

- Claim: Casanova, Fagin and Papadimitriou (PODS 1982; JCSS 28(1):29-59, 1984) establish the core theory of FD and IND interaction. INDs alone have a simple complete axiomatization (reflexivity, projection-permutation, transitivity), and IND implication is PSPACE-complete. For INDs alone, finite and unrestricted implication coincide. For FDs and INDs together they differ, and no complete axiomatization exists in which every rule is k-ary for a fixed k, so none is finite. This holds for both kinds of implication, even when no relation scheme has more than three attributes. A bounded Z3 check with k rows looks only at small finite databases, so it is tied to finite implication and is a refuter, not a prover.
- Confidence: high; vote: 3-0 (three claims merged)
- Evidence: The abstract says 'the decision problem for INDs is shown to be PSPACE-complete', 'finite implication and unrestricted implication are distinct for FDs and INDs taken together', and 'no complete axiomatization ... in which every rule is k-ary for some fixed k'. Implication for general FDs plus INDs is undecidable (Mitchell 1983; Chandra and Vardi 1985), per verifier notes. Those two papers were not verified in this run. The link to bounded checking is the project's own inference.
- Sources: https://perso.liris.cnrs.fr/marc.plantevit/ENS/LIF10X/CM/p171-casanova.pdf

### Cosmadakis, Kanellakis and Vardi (J

- Claim: Cosmadakis, Kanellakis and Vardi (J. ACM 37(1):15-46, 1990, DOI 10.1145/78935.78937) solve FDs plus unary INDs. They give complete axiomatizations and polynomial-time decision procedures: linear time for unrestricted implication and cubic time for finite implication. Because SQL instances are finite, our exact implication checker must use the finite-implication procedure. It is exact only when every FK/IND has a single column, since multi-column INDs with FDs are undecidable.
- Confidence: high; vote: 3-0 (three claims merged)
- Evidence: The abstract says: 'the unrestricted and finite implication problems are different'; 'linear time for unrestricted implication and cubic time for finite implication'. Standard example: R(A,B), A->B and R[A] ⊆ R[B] finitely imply B->A and R[B] ⊆ R[A], but these do not follow in unrestricted implication.
- Sources: https://dblp.org/rec/journals/jacm/CosmadakisKV90, https://projects.csail.mit.edu/jacm/References/cosmadakiskv1990:15.html

### Bernstein (ACM TODS 1(4):277-298, 1976, DOI 10

- Claim: Bernstein (ACM TODS 1(4):277-298, 1976, DOI 10.1145/320493.320489) gives an algorithm that synthesizes a relational schema from a set of FDs and proves the result is in 3NF with the fewest possible relations. Minimality is relative to 3NF schemas that embody the FDs. This is the classical basis of our 3NF synthesis baseline. The original algorithm does not guarantee a lossless join. The candidate-key relation step comes from Biskup, Dayal and Bernstein (SIGMOD 1979) and textbook versions, so if the baseline claims lossless join, cite those as well.
- Confidence: high; vote: 3-0 (two claims merged; minimality had medium verifier confidence)
- Evidence: The abstract says: 'The schema that results from this procedure is proved to be in Codd's third normal form'; 'contain the fewest possible number of relations'. The minimality wording rests on the verifier's recollection of the abstract because the PDF is a scan (medium). The Biskup et al. 1979 citation comes from verifier notes and was not verified separately.
- Sources: https://www.comp.nus.edu.sg/~lingtw/papers/bernstein.pdf

### SMT-based SQL equivalence checkers established bounded symbolic-database encoding, the met

- Claim: SMT-based SQL equivalence checkers established bounded symbolic-database encoding, the method our k=3-row Z3 translation validation reuses. Cosette (Chu, Wang, Weitz, Cheung; CIDR 2017) pairs two engines. A Rosette/SMT refuter searches symbolic relations of bounded size with fresh variables per tuple and increases the bound when it finds no counterexample. A Coq prover handles equivalence over K-relations encoded as UniNomials. VeriEQL (He, Zhao, Wang, Wang; OOPSLA 2024, PACMPL 8) proves and disproves bounded equivalence under a user-given bound N on rows per relation (its overview example uses N=2). It encodes integrity constraints: PK, FK, NOT NULL (used by every query in its Calcite suite), CHECK-style value constraints and auto-increment. Both tools compare two queries, not DDL against a declarative contract. Like ours, their bounded mode can only refute: no counterexample at k rows does not prove equivalence.
- Confidence: high; vote: 3-0 (four claims merged)
- Evidence: Cosette says it 'returns a counterexample ... or a proof of equivalence otherwise' and that 'they only check on symbolic relations of bounded sizes'. VeriEQL describes the overview database as having 'up to 2 rows in each relation (i.e., the input bound is 2)', and its constraints include 'primary key and foreign key constraints that stipulate uniqueness and value references'. Cosette is a prover, not a decision procedure, because SQL equivalence is undecidable in general.
- Sources: https://www.cidrdb.org/cidr2017/papers/p51-chu-cidr17.pdf, https://arxiv.org/pdf/2403.03193

## Caveats

Coverage gaps. No claims survived for themes (c) FD discovery or extraction, including LLM-based extraction (e.g., TANE, FDep, HyFD); (e) translation validation (Pnueli, Siegel, Singerman TACAS 1998; Necula PLDI 2000) and CompCert (Leroy, CACM 2009); (f) LLM plus verifier loops (Clover, Lemur, AlphaVerus, Dafny/Verus/Lean with LLMs); (g) schema matching and LLM-as-judge; and (h) Spider and BIRD. Also unverified in (d): Alloy, SQLSolver and QED. Citations for these must be checked by hand before they go in the paper. They were not checked here.

Refuted. The SchemaAgent role and check details attributed to arXiv 2503.23886 (1-2), and the claim that Siqueira et al. say verification cost cancels productivity gains (0-3).

Preprint status. Text2Schema/RSchema, SchemaBridge (v1 12 Nov 2026, less than 3 weeks old), SQUiD and Siqueira et al. are all arXiv preprints. Cite them with their arXiv version. Their numbers may change. The SchemaBridge abstract writes 'SchemaBench' where it means SchemaBridge. The paper also uses the term 'Text2Schema' for its task, so make clear it is distinct from our project and from Wang et al.

Theory scope. The CKV exactness applies to unary INDs under finite implication (cubic). Multi-column FKs plus FDs are undecidable (Mitchell 1983; Chandra and Vardi 1985, cited from verifier notes, not checked). Bernstein 1976 alone does not give lossless join.

BibTeX-ready keys (verified fields only).
- wang2025text2schema: arXiv:2503.23886, 2025.
- chakrabarti2026schemabridge: Chakrabarti, Yang, Khan, Link, arXiv:2611.17044, 2026.
- sadia2025squid: arXiv:2505.19025.
- siqueira2026limitations: arXiv:2605.11986.
- divljan2025llmtool: Divljan and Brdjanin, ER 2025 Companion, CEUR-WS Vol-4099, pp. 343-347.
- avignone2025describe: Information 16(5):368, doi:10.3390/info16050368.
- casanova1984ind: JCSS 28(1):29-59, 1984; PODS 1982 pp. 171-176, doi:10.1145/588111.588141.
- cosmadakis1990unary: JACM 37(1):15-46, doi:10.1145/78935.78937.
- bernstein1976synth: TODS 1(4):277-298, doi:10.1145/320493.320489.
- chu2017cosette: CIDR 2017.
- he2024veriEQL: PACMPL 8(OOPSLA1), Art. 132, 2024, arXiv:2403.03193.

## Open questions

- Which LLM plus formal-verifier feedback-loop papers (Clover, Lemur, AlphaVerus, LLM-generated Dafny/Verus/Lean specs, counterexample-guided repair) and which translation-validation and CompCert citations should anchor themes (e), (f) and (g)? None were verified in this run.
- Has anyone extracted functional dependencies from natural-language requirements with an LLM, and how does that compare with data-driven FD discovery (TANE, HyFD)?
- Does SchemaAgent, the Text2Schema system, actually check normal forms or keys with symbolic tools? The refuted claim leaves its verification story unclear, and it is the most direct baseline.
- Do SQLSolver, QED or Alloy-based schema analyses encode FDs or INDs over unbounded or finite instances in a way that our k=3 bounded check could be compared to or upgraded with?

## Refuted

- (1-2) SchemaAgent is an LLM multi-agent framework with six roles: Product Manager, Conceptual Model Designer, Conceptual Model Reviewer, Logical Model Designer, QA Engineer and Test Executor. Its checks are rule-based and tool-assisted (Armstrong-axiom closure for keys and lossless decomposition, plus SQLite execution of the DDL). It does not formally verify 3NF or constraints. [https://arxiv.org/abs/2503.23886]
- (0-3) The authors conclude that the cost of checking LLM-generated conceptual models may cancel out the productivity gain. This supports an automated formal verification step such as Z3 translation validation over manual review. [https://arxiv.org/abs/2605.11986]

## Sources

- https://arxiv.org/abs/2503.23886 (primary; LLM text-to-schema and RSchema benchmark)
- https://arxiv.org/pdf/2611.17044 (primary; LLM text-to-schema and RSchema benchmark)
- https://arxiv.org/abs/2505.19025 (primary; LLM text-to-schema and RSchema benchmark)
- https://arxiv.org/abs/2605.11986 (primary; LLM text-to-schema and RSchema benchmark)
- https://ceur-ws.org/Vol-4099/ER25_PAD_Divljan.pdf (primary; LLM text-to-schema and RSchema benchmark)
- https://doi.org/10.3390/info16050368 (primary; LLM text-to-schema and RSchema benchmark)
- https://dblp.org/rec/journals/jacm/CosmadakisKV90 (primary; Classical design theory and dependency implication)
- https://perso.liris.cnrs.fr/marc.plantevit/ENS/LIF10X/CM/p171-casanova.pdf (primary; Classical design theory and dependency implication)
- https://www.comp.nus.edu.sg/~lingtw/papers/bernstein.pdf (primary; Classical design theory and dependency implication)
- https://arxiv.org/pdf/2403.03193 (primary; SMT verification of SQL and schema constraints)
- https://www.cidrdb.org/cidr2017/papers/p51-chu-cidr17.pdf (primary; SMT verification of SQL and schema constraints)
- https://par.nsf.gov/biblio/10548354-proving-query-equivalence-using-linear-integer-arithmetic (primary; SMT verification of SQL and schema constraints)
- https://core.ac.uk/download/55634349.pdf (primary; SMT verification of SQL and schema constraints)
- https://doi.org/10.1007/BFb0054170 (unreliable; Translation validation and verified compilers)
- https://doi.org/10.1145/349299.349314 (primary; Translation validation and verified compilers)
- https://xavierleroy.org/publi/compcert-CACM.pdf (primary; Translation validation and verified compilers)
- https://doi.org/10.1145/1328438.1328444 (primary; Translation validation and verified compilers)
- https://doi.org/10.1145/3453483.3454030 (primary; Translation validation and verified compilers)
- https://www.wisdom.weizmann.ac.il/~verify/publications/1998/pss98.html (unreliable; Translation validation and verified compilers)
- https://arxiv.org/pdf/2310.17807 (primary; LLM plus verifier feedback loops)
- https://proceedings.iclr.cc/paper_files/paper/2024/file/0c86142265c5e2c900613dd1d031cb90-Paper-Conference.pdf (primary; LLM plus verifier feedback loops)
- https://www.andrew.cmu.edu/user/bparno/papers/alpha-verus.pdf (primary; LLM plus verifier feedback loops)

---

# Second run: gaps (c, e, f, g, h) (deep-research run wf_2cf83eb4-2fd, 2026-12-01)

## Summary

Of the five themes, the verified claims cover only (e) translation validation and verified compilers, (f) LLMs with formal verifiers, and (c) functional dependency discovery. Themes (g) schema matching and LLM-as-a-judge and (h) Text-to-SQL have no surviving claims, and neither do Alloy, SQLSolver or QED. Those gaps are still open and need another search pass.

For (e), Leroy's CACM 2009 CompCert paper defines translation validation (citing Pnueli et al. TACAS'98 and Necula PLDI 2000). In that approach an unverified compiler is paired with an incomplete validator that answers false when it cannot prove S ≈ C. A verified validator gives guarantees as strong as a verified compiler. This is the basis for pairing our Z3 contract-to-DDL check with a Lean proof. CakeML (POPL 2014) is the end-to-end verified alternative. Ryabtsev and Strichman (CAV 2009) show translation validation applied to a model-to-code generator.

For (f), Clover, Lemur, Baldur, AlphaVerus and nl2postcond all show the same "untrusted LLM, trusted checker" pattern. AlphaVerus's reward-hacking filter and nl2postcond's correctness and discriminative-power metrics both show that passing a verifier does not prove the spec matches the intent.

For (c), every classical FD discovery algorithm works from data: TANE, the seven-algorithm Papenbrock et al. VLDB 2015 study, and HyFD (SIGMOD 2016). The closest prior work to our FD pipeline is Miffie (arXiv 2025). It normalizes schemas with an LLM generator and an LLM verifier, but has no explicit FD extraction and no solver. That is the gap our Z3-verified 2NF/3NF pipeline fills.

## Findings

- Claim: (e) In translation validation the compiler is not verified. A boolean Validate(S,C) checks S ≈ C after each compilation. Because equivalence is undecidable in general, validators are incomplete and must answer false when they cannot prove it. An unverified compiler plus a verified validator (a proof that Validate=true implies S ≈ C) gives guarantees as strong as a verified compiler; an unverified validator does not. Relation to us: the Z3 two-sided bounded check is a per-run validator, and the Lean proof covers the compiler side. Its being bounded and unverified means it is weaker than Leroy's verified-validator ideal, and the paper should say so.
  - Confidence: high; vote: 3-0 (merged claims 1, 2)
  - Evidence: 3-0 votes; Section 2 of Leroy's author PDF, quoted directly. Pnueli and Necula were checked only through Leroy's reference list, not from their own papers.
  - Sources: Leroy, X. Formal verification of a realistic compiler. CACM 52(7):107-115, 2009. DOI 10.1145/1538788.1538814; https://xavierleroy.org/publi/compcert-CACM.pdf; Pnueli, Siegel, Singerman. Translation validation. TACAS 1998, LNCS 1384, pp. 151-166 (as cited in Leroy 2009); Necula. Translation validation for an optimizing compiler. PLDI 2000, pp. 83-95 (as cited in Leroy 2009)

- Claim: (e) CompCert: the paper reports the development of a compiler from Clight (a large subset of C) to PowerPC assembly and its proof of semantic preservation, both done in Coq. This is the canonical verified compiler. Our Lean soundness proof of the contract compiler is a much smaller version of the same idea.
  - Confidence: high; vote: 3-0 (claim 0)
  - Evidence: Abstract quote. Caveats: the PowerPC-only scope describes the 2009 paper (later versions target x86, ARM, RISC-V and AArch64), and collaborators contributed to parts of the work. POPL 2006 verified the back end only.
  - Sources: https://cacm.acm.org/magazines/2009/7/32099-formal-verification-of-a-realistic-compiler/fulltext; DOI 10.1145/1538788.1538814

- Claim: (e) CakeML is a verified implementation of a substantial subset of Standard ML, delivered as an x86-64 REPL. Its theorem says the REPL prints only results the semantics permits. The paper motivates verified compilation by noting that an unverified compiler is a large part of the trusted computing base. This is end-to-end verification done once, as opposed to per-run translation validation.
  - Confidence: high; vote: 3-0 (merged claims 3, 4)
  - Evidence: Abstract and Section 1, checked in the primary PDF. When paraphrasing, keep the paper's hedges 'to our knowledge' and 'general-purpose languages'. The guarantee is partial, since the REPL may stop early, for example on running out of memory.
  - Sources: Kumar, Myreen, Norrish, Owens. CakeML: A Verified Implementation of ML. POPL 2014. DOI 10.1145/2535838.2535841; https://www.cl.cam.ac.uk/~mom22/popl14.pdf

- Claim: (e) Ryabtsev and Strichman built a translation validation tool for the Real-Time Workshop code generator, which turns Simulink models into optimized C. It is a precedent for validating a domain-specific model-to-code generator, which is closer to our contract-to-DDL compiler than a general-purpose compiler is. A stronger claim, that it performs the same per-run check as our Z3 validator, was refuted 0-3, so do not equate the two.
  - Confidence: medium; vote: 3-0 (claim 5); related claim refuted 0-3
  - Evidence: Single primary source. The verifier could not open the Springer page and checked the claim from memory of the abstract.
  - Sources: Ryabtsev, Strichman. Translation Validation: From Simulink to C. CAV 2009, LNCS 5643, pp. 696-701. DOI 10.1007/978-3-642-02658-4_57

- Claim: (f) Clover (Sun, Sheng, Padon, Barrett) checks that code, docstrings and Dafny annotations agree with each other, using LLM reconstruction together with the Dafny verifier. On CloverBench it accepts up to 87% of correct instances and rejects every adversarial incorrect one. It is a filter, not a counterexample-driven repair loop, so it is close to, but weaker than, our revise loop.
  - Confidence: high; vote: 3-0 (merged claims 6, 7)
  - Evidence: Abstract quotes. 87% is the best configuration, and the adversarial instances were written by the authors.
  - Sources: Sun, Sheng, Padon, Barrett. Clover: Closed-Loop Verifiable Code Generation. SAIV 2024 (LNCS); arXiv 2310.17807

- Claim: (f) Lemur (Wu, Barrett, Narodytska, ICLR 2024) combines LLMs with automated reasoners for program verification. It states the method as derivation rules and proves them sound, so an LLM error can cost completeness but cannot produce a wrong verdict. This is the clearest precedent for our 'untrusted LLM, trusted checker' design (Z3 plus Lean).
  - Confidence: high; vote: 3-0 (merged claims 8, 9)
  - Evidence: Official proceedings abstract. Soundness depends on the underlying verifier being sound.
  - Sources: https://proceedings.iclr.cc/paper_files/paper/2024/hash/0c86142265c5e2c900613dd1d031cb90-Abstract-Conference.html

- Claim: (f) Baldur (First, Rabe, Ringer, Brun) generates whole Isabelle/HOL proofs in one pass instead of one step at a time. It also repairs a failed proof using the failed attempt plus the checker's error message. This is verifier-feedback repair, comparable to our LLM revision loop.
  - Confidence: high; vote: 3-0 (merged claims 10, 11)
  - Evidence: Abstract quotes. Call it a single repair round with a fine-tuned model, not an open-ended loop; this detail was not checked against the paper body.
  - Sources: First, Rabe, Ringer, Brun. Baldur: Whole-Proof Generation and Repair with Large Language Models. ESEC/FSE 2023. DOI 10.1145/3611643.3616243; arXiv 2303.04910

- Claim: (f) AlphaVerus (Aggarwal, Parno, Welleck, ICML 2025) bootstraps formally verified code generation by translating programs from a higher-resource language. Its Treefinement step is a tree search that refines programs using verifier feedback. A filtering phase removes misaligned specs and programs to prevent reward hacking, which shows that passing the verifier does not prove the spec matches the intent. That is the spec-fidelity gap our contract pipeline also faces.
  - Confidence: high; vote: 3-0 (merged claims 12, 13, 14)
  - Evidence: ICML poster-page abstract. The abstract does not name Verus; cite arXiv 2412.06176 for the claim that the target is Verus and Rust. The filter is an LLM critique, not a formal check.
  - Sources: https://icml.cc/virtual/2025/poster/43780; arXiv 2412.06176

- Claim: (f) nl2postcond (Endres, Fakhoury, Chakraborty, Lahiri) is the task of turning natural-language intent into formal postconditions with LLMs. It scores generated specs by correctness (accepting correct tests) and discriminative power (rejecting buggy mutants). This parallels our NL-to-contract step and supports judging contracts by soundness and completeness checks rather than surface similarity. Their checks are empirical (tests and mutants); ours are formal (Z3).
  - Confidence: high; vote: 3-0 (merged claims 15, 16)
  - Evidence: Abstract. Cite the FSE 2024 version. Verified from memory, without fetching the page.
  - Sources: Endres, Fakhoury, Chakraborty, Lahiri. Can Large Language Models Transform Natural Language Intent into Formal Method Postconditions? Proc. ACM Softw. Eng. 1(FSE), 2024. DOI 10.1145/3660791; arXiv 2310.01831

- Claim: (c) Classical FD discovery works from data. TANE partitions rows by attribute values so FD validity tests are fast. Papenbrock et al. re-implemented and compared seven algorithms (TANE, FUN, FD_Mine, DFD, Dep-Miner, FastFDs, FDep), all of which find every minimal non-trivial FD that holds in a data instance. By the authors' extrapolation, none of them scales to 100 columns by 1M rows. HyFD combines sampling and induction with validation and reports beating all seven. All of these need data; text2schema extracts FDs from NL requirements before any data exists.
  - Confidence: high; vote: 3-0 (merged claims 17-21)
  - Evidence: Primary abstracts. The VLDB 2015 conclusion was checked in the PDF. Describe the scalability limit as extrapolated, not measured. HyFD's result comes from the authors' own benchmark; later algorithms (DynFD, FDHits) report improvements over it.
  - Sources: Huhtala, Kärkkäinen, Porkka, Toivonen. TANE. The Computer Journal 42(2):100-111, 1999. DOI 10.1093/comjnl/42.2.100; Papenbrock et al. Functional Dependency Discovery: An Experimental Evaluation of Seven Algorithms. PVLDB 8(10), 2015. DOI 10.14778/2794367.2794377; Papenbrock, Naumann. A Hybrid Approach to Functional Dependency Discovery. SIGMOD 2016, pp. 821-833 (pages not confirmed). DOI 10.1145/2882903.2915203

- Claim: (c) Miffie (Jo, Lee, Kim) normalizes schemas with two LLMs: GPT-4 generates the schema and o1-mini verifies it, returning a binary verdict per normal form plus feedback, until the schema passes. It has no explicit FD extraction and no algorithmic check such as attribute closure. This is the closest prior work to our FD-to-2NF/3NF pipeline, which replaces the LLM judge with a Z3 verifier over extracted FDs.
  - Confidence: medium; vote: 3-0 (merged claims 22, 23)
  - Evidence: Checked in the v2 text. It is a single source, a preprint with no peer-reviewed venue. Calling it 'closest' is our judgment; no broad search for other LLM normalization work was done.
  - Sources: Jo, Lee, Kim. Database Normalization via Dual-LLM Self-Refinement. arXiv 2508.17693 (v2, 2026), preprint

## Caveats

Coverage is uneven. No claims survived for theme (g): Rahm and Bernstein VLDBJ 2001, Valentine ICDE 2021, LLM schema matching from 2024-2026, and MT-Bench and LLM-judge biases. None survived for theme (h): Spider, BIRD, or a Text-to-SQL survey. None survived for Alloy, SQLSolver, QED, LeanDojo, or SMT counterexample-guided repair, nor for any NLP/LLM work that extracts FDs or integrity constraints from text. Cite these only after checking them separately.

Pnueli et al. and Necula were confirmed only through Leroy's reference list, not from the primary PDFs.

Some details were verified from memory rather than fetched: Ryabtsev and Strichman, nl2postcond, HyFD's result, Baldur's fine-tuned repair model, and the HyFD page range 821-833.

Miffie is an arXiv preprint.

Time sensitivity: the LLM+verifier results date from 2023-2025 and the area moves quickly. HyFD is no longer state of the art.

Reported numbers come from the authors' own benchmarks: Clover's 87% is the best configuration, and the Papenbrock et al. scalability limits are extrapolated.

Analogies to text2schema are our own framing, not claims made by the sources. One analogy was refuted 0-3: do not say Ryabtsev and Strichman perform the same per-run check as our Z3 validator. Our bounded, unverified Z3 validator is weaker than Leroy's 'verified validator'.

## Open questions

- Has any peer-reviewed work extracted functional dependencies or integrity constraints from natural-language requirements with NLP or LLMs, and is there formal verification of such extraction?
- Can Alloy (Jackson, TOSEM 2002), SQLSolver (SIGMOD 2024) and QED be verified from primary sources, and how do their bounded or complete equivalence checks compare to our two-sided bounded Z3 validation?
- Which 2024-2026 LLM schema-matching papers and LLM-as-a-judge bias studies (position bias, verbosity bias, self-preference, from Zheng et al. NeurIPS 2023 onward) should anchor the evaluation-methodology paragraph?
- Is there prior work on verified validators (with a proof in Coq or Lean) for SQL or DDL generators, which would close the gap between our unverified Z3 check and Leroy's verified-validator guarantee?

## Refuted

- (0-3) Translation validation formally establishes semantic equivalence between a code generator's source and target. This is the same per-run check that the text2schema Z3 contract-to-DDL validator performs. [https://link.springer.com/chapter/10.1007/978-3-642-02658-4_57]
