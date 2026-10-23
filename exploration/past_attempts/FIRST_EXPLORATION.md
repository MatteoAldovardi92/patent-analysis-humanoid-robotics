# Human-robotics patent discovery: NLP project, Stage 1

> **Status:** Archived / Historical Sandbox Note. For the active operational roadmap and pipeline sequence (OpenAlex harvesting $\to$ KeyBERT MMR $\to$ 3-Pillar mapping $\to$ Exit Gate $\to$ CPC mining), refer to [`exploration/NEXT_STEPS.md`](file:///Users/matteoaldovardi/Desktop/patent-analysis-humanoid-robotics/exploration/NEXT_STEPS.md) and [`docs/MASTERPLAN.md`](file:///Users/matteoaldovardi/Desktop/patent-analysis-humanoid-robotics/docs/MASTERPLAN.md).

---

Let's build this as a small, reproducible Python project that starts with classical NLP and progressively adds semantic embeddings and CPC analysis. With 100 seed patents containing titles, abstracts, and CPC codes, you have enough data to build a useful prototype and learn the core methods.

The objective is not to train a classifier to predict whether a patent is about robotics. Your seed patents are already relevant. Instead, we want to extract technical vocabulary, discover related terminology, and identify classification codes that can expand your search beyond the original 100 patents.

## Project roadmap

Stage 1 — Lexical baseline

Start here

Load the CSV/Excel file, clean the text, extract n-grams, and rank candidate terms with TF-IDF.

Stage 2 — Semantic embeddings

Represent abstracts as vectors, retrieve semantically similar phrases, and compare their discoveries with the lexical baseline.

Stage 3 — CPC mining

Parse CPC codes, rank their frequency, examine co-occurrences, and use the most promising codes to construct new patent queries.

Stage 4 — Query expansion

Combine validated terms and CPC codes into a broader search strategy and inspect newly retrieved patents.

We'll implement Stage 1 first, but structure the outputs so that the next stages can reuse them.

## 1. Set up the data

Assume your file contains one patent per row and columns named `title`, `abstract`, and `cpc`.

Example:

| title                                   | abstract                                         | cpc                |
| --------------------------------------- | ------------------------------------------------ | ------------------ |
| Robotic exoskeleton for gait assistance | A wearable device assists lower-limb movement... | A61H3/00; B25J9/00 |
| Humanoid robot joint mechanism          | A robotic joint provides controlled movement...  | B25J17/00          |

The examples are illustrative. Your actual column names and CPC formatting may differ.

Install the basic dependencies in your existing Python environment:

```
python -m pip install pandas scikit-learn openpyxl matplotlib
```

You don't need PyTorch, a GPU, or a vector database for the first stage.

## 2. Stage 1A — Load and validate the corpus

Run this as the first cell in a Jupyter notebook. It supports CSV and Excel files, standardises column names, checks for missing fields, and creates a combined text field.

```
from pathlib import Pathimport pandas as pd# Change this to the path of your file.FILE_PATH = Path("human_robotics_patents.csv")if FILE_PATH.suffix.lower() == ".csv":    df = pd.read_csv(FILE_PATH)elif FILE_PATH.suffix.lower() in {".xlsx", ".xls"}:    df = pd.read_excel(FILE_PATH)else:    raise ValueError("Expected a CSV or Excel file.")# Standardise column names.df.columns = df.columns.str.strip().str.lower()required = {"title", "abstract", "cpc"}missing = required - set(df.columns)if missing:    raise ValueError(        f"Missing required columns: {sorted(missing)}. "        f"Available columns: {df.columns.tolist()}"    )# Preserve the original data; make a working copy.df = df.copy()for col in ["title", "abstract", "cpc"]:    df[col] = df[col].fillna("").astype(str).str.strip()# Remove rows with no useful textual content.df = df[    df["title"].ne("") | df["abstract"].ne("")].copy()
```

Why combine title and abstract? Titles tend to be concise and technically informative, whereas abstracts provide context. Together they provide a reasonable starting representation for terminology discovery.

One caveat: two patents can share a title, and a single invention can have multiple related patent publications. Later, if your dataset contains publication numbers or family IDs, use those to detect duplicates rather than relying on titles alone.

## 3. Stage 1B — Extract candidate keywords with TF-IDF

TF-IDF stands for Term Frequency–Inverse Document Frequency. It is a classical information-retrieval method, not a neural network.

Its intuition is simple:

- A term should receive a higher score when it is important within a document.
- A term should receive a lower score when it occurs in nearly every document.

For term \\(t\\) in document \\(d\\), a common definition is

# $$ \operatorname(t,d)

\operatorname(t,d) \log\left(\frac(t)}\right), $$

where:

- \\(N\\) is the number of documents;
- \operatornameDIL0(t,d) measures the frequency of term \\(t\\) in document \\(d\\);
- \operatornameDIL1(t) counts how many documents contain the term.

In this project, we'll use scikit-learn's implementation, which applies its own default term-frequency and inverse-document-frequency conventions, including smoothing. The formula above expresses the underlying idea rather than every implementation detail.

### Why n-grams matter

If you extract only individual words, you might find `robot`, `joint`, `motion`, and `control`. But patent queries often benefit from phrases such as:

- `robotic joint`
- `motion control`
- `human robot interaction`

An n-gram is a contiguous sequence of \\(n\\) tokens. Setting `ngram_range=(1, 3)` allows unigrams, bigrams, and trigrams.

Run the following cell:

```
import refrom sklearn.feature_extraction.text import TfidfVectorizer# A deliberately conservative stop-word list.# Extend it only after inspecting your actual corpus.custom_stop_words = DIL2vectorizer = TfidfVectorizer(    lowercase=True,    stop_words="english",    ngram_range=(1, 3),    min_df=2,    max_df=0.90,    sublinear_tf=True,    strip_accents="unicode",    token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9-]*\b",)X = vectorizer.fit_transform(df["text"])terms = vectorizer.get_feature_names_out()print("Document-term matrix:", X.shape)print("Number of candidate terms:", len(terms))print("Matrix sparsity:", 1 - X.nnz / (X.shape[0] * X.shape[1]))
```

The resulting matrix \\(X\\) has shape \\(N \times V\\), where \\(N\\) is the number of patents and \\(V\\) is the vocabulary size.

Entry X\_DIL3 is the TF-IDF weight of term \\(j\\) in patent \\(i\\).

For 100 documents, this matrix should generally be manageable on a normal laptop.

A few parameters deserve attention:

| Parameter            | Purpose                                                |
| -------------------- | ------------------------------------------------------ |
| `min_df=2`           | Excludes terms appearing in only one document          |
| `max_df=0.90`        | Excludes terms appearing in more than 90% of documents |
| `ngram_range=(1, 3)` | Considers one-, two-, and three-token phrases          |
| `sublinear_tf=True`  | Uses a logarithmic transformation of term frequency    |

These settings are starting points, not universal truths. In a corpus of 100 patents, a genuinely important term may appear in only one patent. We should therefore eventually compare this vocabulary with a second run using `min_df=1`.

The `custom_stop_words` set above is declared but not yet passed to the vectorizer. To apply it correctly alongside English stop words, replace the vectorizer initialization with:

```
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDSstop_words = sorted(    set(ENGLISH_STOP_WORDS) | custom_stop_words)vectorizer = TfidfVectorizer(    lowercase=True,    stop_words=stop_words,    ngram_range=(1, 3),    min_df=2,    max_df=0.90,    sublinear_tf=True,    strip_accents="unicode",    token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9-]*\b",)X = vectorizer.fit_transform(df["text"])terms = vectorizer.get_feature_names_out()
```

Use this second version as the definitive cell. We should avoid removing words such as `robot`, `device`, `actuator`, or `system` indiscriminately: although some are generic, they can be meaningful when combined into technical phrases.

## 4. Stage 1C — Rank and inspect the candidate terms

The vectorizer has generated weights for each term in each patent. We now need a ranking that is useful for discovery.

A simple first approach is to compute the average TF-IDF weight of each term across all documents. We will also calculate document frequency, which tells us how many patents contain the term.

```
import numpy as np# Average TF-IDF weight across the corpus.mean_tfidf = np.asarray(X.mean(axis=0)).ravel()# Number of patents in which each term has a nonzero weight.document_frequency = np.asarray(X.getnnz(axis=0)).ravel()keywords = pd.DataFrame(
```