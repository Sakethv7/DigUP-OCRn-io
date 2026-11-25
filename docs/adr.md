# Decision records

Status: proposed, waiting for review. Date: 2026-11-24.

ADR-0001 already exists at [decisions/0001-local-first-retrieval-boundary.md](decisions/0001-local-first-retrieval-boundary.md). It keeps DigUp as the only index. This file does not change it. ADR-0001 has no Visual Level chart. I did not add one, because you did not ask me to touch it.

The three ADRs below share one explainer: [adr-0002-page-scoped-parse-gate.html](visuals/adr-0002-page-scoped-parse-gate.html).

## Visual Level

```mermaid
flowchart TD
    A[ADR-0002: parse only baseline failures, one file per page] --> D[Experiment design]
    B[ADR-0003: choose the engine by flag and prove it from the log] --> D
    C[ADR-0004: freeze the test in git and append results only] --> D
    D --> E{Do all three guards hold in a run?}
    E -- yes --> F[Row enters the ledger as valid evidence]
    E -- no --> G[Run is void and output is deleted]

    classDef new fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef fail fill:#fee2e2,stroke:#dc2626,color:#111827
    class A,B,C,D,E,F new
    class G fail
```

Blue means new in this change. Red means the failure path. Each ADR is one guard. A run counts as evidence only if all three hold.

---

## ADR-0002: Parse only baseline failures, and write one Markdown file per page

### Visual Level

```mermaid
flowchart TD
    A[Ask the question on the original in DigUp] --> B{Is the expected page in the top three?}
    B -- yes --> C[Log a pass and skip parsing]
    B -- no --> D[Parse the whole document]
    D --> E{Did the parser return every page?}
    E -- no --> F[Log a parse failure and stop for this document]
    E -- yes --> G[Write one Markdown file and one JSON file per page]
    G --> H[Index the page files in the isolated folder]

    classDef today fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef new fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef fail fill:#fee2e2,stroke:#dc2626,color:#111827
    class A,B,C today
    class D,E,G,H new
    class F fail
```

Grey exists today. Blue is new. Red is failure. Explainer: [adr-0002-page-scoped-parse-gate.html](visuals/adr-0002-page-scoped-parse-gate.html).

**Context.** DigUp already finds most documents. Parsing everything adds cost and noise with no hypothesis behind it. A reviewer must also be able to check one retrieval hit against one page of the original.

**Options.**

1. Parse every document, one Markdown file per document.
2. Parse only baseline failures, one Markdown file per document.
3. Parse only baseline failures, one Markdown file per page.
4. Parse only baseline failures, one file per chunk.

**Choice.** Option 3. A page is the smallest unit a person can compare to the source in a few seconds. A chunk is not stable between parser versions.

**Consequences.** Every file maps to one source page. All ten questions run again at the end to catch regressions.

**What we give up.**

- More files in the DigUp index.
- A table that spans two pages splits into two files. A header may sit apart from its values. The fidelity check must flag this.
- The Tesseract vs OCRia comparison covers only the failing documents. With 3 or 4 documents, it cannot support a general claim.

---

## ADR-0003: Choose the OCR engine with an explicit flag, and prove it from the log

### Visual Level

```mermaid
flowchart TD
    A[Stage script gets an engine name] --> B[Pass the engine flag to LiteParse]
    B --> C[Parse the document]
    C --> D{Does the log signature match the requested engine?}
    D -- yes --> E[Write engine name and version into every page file]
    D -- no --> F[Abort the run and delete derived output]
    E --> G[Ledger row records engine_asserted as true]

    classDef new fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef fail fill:#fee2e2,stroke:#dc2626,color:#111827
    class A,B,C,D,E,G new
    class F fail
```

Blue is new. Red is failure. Explainer: [adr-0002-page-scoped-parse-gate.html](visuals/adr-0002-page-scoped-parse-gate.html).

**Context.** After OCRia-nano is installed, a tool can choose it by default. Then a "Tesseract" run silently uses OCRia and the comparison is false. This is the main way the experiment could mislead us.

**Options.**

1. Trust the tool default.
2. Pass an explicit flag and trust it.
3. Pass an explicit flag, then assert from the parser's own log. The log does not name the engine (plumbing test), so the assertion checks a signature: `table model` lines appear only for ocria-nano.

**Choice.** Option 3. The flag states intent. The log signature shows what happened. We abort if they differ. We never rely on the default.

**Consequences.** Every page file and every ledger row names the engine and its version.

**What we give up.** The script must parse LiteParse log output, and the signature is indirect: it is the presence of table-model lines, not an engine name. If LiteParse changes its log format, the assertion breaks and the run aborts. That is safe, but it costs time.

---

## ADR-0004: Freeze the test in git and make the ledger append-only

### Visual Level

```mermaid
flowchart TD
    A[Write manifest, questions and thresholds] --> B[Commit them and note the hash]
    B --> C[Start a run]
    C --> D{Does the working tree match the frozen commit?}
    D -- yes --> E[Append result rows with the commit hash]
    D -- no --> F[Refuse to run]
    E --> G[Read the ledger after the run to form the next hypothesis]
    G --> H[Write a new frozen experiment with a new hash]

    classDef new fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef fail fill:#fee2e2,stroke:#dc2626,color:#111827
    class A,B,C,D,E,G,H new
    class F fail
```

Blue is new. Red is failure. Explainer: [adr-0002-page-scoped-parse-gate.html](visuals/adr-0002-page-scoped-parse-gate.html).

**Context.** If we can edit a question after seeing results, we can make any parser look good. We also want to learn from each run.

**Options.**

1. Keep fixtures in a loose folder. Trust ourselves.
2. Commit fixtures. Record the hash in each row.
3. Commit fixtures, record the hash, and make the script refuse a dirty tree.

**Choice.** Option 3. Reasoning happens between runs. Measurement happens inside a run. The two never mix. A new hypothesis creates a new frozen experiment with a new hash.

**Consequences.** Old rows stay valid. The ledger is a plain JSONL file that the script only appends to.

**What we give up.** We cannot fix a bad question mid-run. A typo costs a full new experiment. The ledger is append-only by convention. A person can still edit the file by hand. Git history is the audit trail.
