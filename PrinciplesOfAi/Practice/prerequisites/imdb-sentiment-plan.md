# IMDB Review Sentiment Analysis – Assignment Plan

## Top-Level Overview

**Goal:** One Jupyter notebook (`IMDB_Sentiment_Analysis.ipynb`) solving binary sentiment classification (positive/negative) on the Kaggle "IMDB Dataset of 50K Movie Reviews" (`IMDB Dataset.csv`, columns `review`, `sentiment`). The notebook follows the assignment steps: choose dataset → open → explore → train → test. It compares several models. It must be submitted **with all cell outputs already executed**.

**Approach:**
- Run on Google Colab (GPU). The CSV is downloaded inside the notebook with `kagglehub.dataset_download("lakshmi25npathi/imdb-dataset-of-50k-movie-reviews")` (public dataset, works without Kaggle credentials; verified locally). No Google Drive is used.
- Models compared on the same train/val/test split:
  1. Baseline: TF-IDF + Logistic Regression (scikit-learn).
  2. Neural network 1: Keras `TextVectorization`/`Tokenizer` + `Embedding` + `Bidirectional LSTM` (the "NN of choice").
  3. (Optional, if time) Neural network 2: `Embedding` + `GlobalAveragePooling`/1D-CNN, as a lightweight comparison.
- Evaluation: accuracy, precision/recall/F1, confusion matrix, learning curves, and error analysis (misclassified reviews).
- Notebook must be explainable in person (week 12 = 9 pts, week 13 = 6 pts), so markdown cells should explain every step and decision.

**Non-goals:** fine-grained emotion labels, transformers/pretrained LMs, hyperparameter search beyond a small, justified one.

**Conventions found in repo:** course notebooks use Keras (`tensorflow.keras...Tokenizer`, `pad_sequences`), pandas, `sklearn.model_selection.train_test_split`, `Counter`, `## ` markdown section headings, and Colab (T4 GPU) metadata. Environment in [`pixi.toml`](pixi.toml): Python 3.12, TF >= 2.18, scikit-learn, nltk, pandas, matplotlib. EDA reference: [`10_01.Basics of NNs in TensorFlow.ipynb`](10_01.Basics%20of%20NNs%20in%20TensorFlow.ipynb) (head, class counts, distributions, plots).

**Important constraint:** Outputs must be present in the saved `.ipynb`. The notebook must therefore be executed end-to-end (on Colab by the user, or locally via `jupyter nbconvert --execute` if the agent can run it) and re-checked before submission. The CSV is downloaded by the notebook itself via `kagglehub`.

---

## Sub-Tasks

### 1. Notebook skeleton, setup and data loading
- **Intent:** Create the notebook with title/intro, imports, Colab setup, Kaggle download and loading of the CSV.
- **Expected Outcomes:** Notebook opens; the dataset loads into a DataFrame; `head()`, shape and dtypes are displayed; reproducible random seeds set.
- **Todo List:**
  1. Markdown intro: problem statement, dataset source/link, plan of experiments.
  2. Imports (numpy, pandas, matplotlib, sklearn, tensorflow/keras, re, Counter) and seed setting.
  3. `kagglehub` download cell setting `data_path`, GPU availability check (`tf.config.list_physical_devices`).
  4. `pd.read_csv`, show `head()`, `shape`, `info()`, null/duplicate check.
- **Relevant Context:** [`11.2 Solution - Newsgroup.ipynb`](11.2%20Solution%20-%20Newsgroup.ipynb) loading cells; [`pixi.toml`](pixi.toml); DataFrame variable `df`, column names `review` and `sentiment`, global seed variable `SEED = 42`, dataset file path variable `data_path` (from `kagglehub.dataset_download`, joined with `IMDB Dataset.csv`).
- **Status:** [x] done

### 2. Exploratory data analysis
- **Intent:** Understand the data before modeling (as in lecture 10.01).
- **Expected Outcomes:** Plots and printed statistics with a markdown interpretation under each.
- **Todo List:**
  1. Class balance (`value_counts`, bar plot).
  2. Review length distribution (words/characters) overall and per class (histograms, describe()).
  3. Most frequent words per class (after simple stopword removal) and top bigrams optionally; optional word cloud-free bar charts.
  4. Show a few example positive/negative reviews; note HTML tags (`<br />`), punctuation, mixed casing.
  5. Duplicates findings and their handling decision.
- **Relevant Context:** [`10_01.Basics of NNs in TensorFlow.ipynb`](10_01.Basics%20of%20NNs%20in%20TensorFlow.ipynb) for EDA style. EDA findings and context for downstream tasks:
  - **Class Balance:** Exactly 25,000 positive and 25,000 negative reviews (50.0% / 50.0%). Baseline accuracy for random guessing is 50.0%.
  - **Lengths & Max Sequence Length:** Right-skewed distribution; median = 173 words (970 chars), mean = 231.2 words (1,309.4 chars), 75th percentile = 280 words, 90th percentile = 451 words, 95th percentile = 590 words, 99th percentile = 908 words, max = 2,470 words. Recommended sequence length for Bi-LSTM is `max_len = 250`–`500` tokens.
  - **New DataFrame Columns Added:** `char_count` (character count) and `word_count` (token count).
  - **Text Artifacts:** 29,200 reviews (58.40%) contain `<br />` HTML tags (201,948 total occurrences), and 38.26% contain ALL-CAPS words. Sub-task 3 should strip HTML tags and convert text to lowercase.
  - **Duplicates Decision:** 418 duplicate rows (0.84%) detected with 0 conflicting sentiment labels. Decision: drop duplicates (`df.drop_duplicates()`) at the start of Sub-task 3 before stratified splitting, yielding 49,582 unique reviews without data leakage across train/val/test splits.
- **Status:** [x] done

### 3. Preprocessing and data splitting
- **Intent:** Clean text and build consistent train/validation/test sets used by every model.
- **Expected Outcomes:** Cleaned text column; label column encoded 0/1; stratified split (e.g. 80/10/10 or 70/15/15) with printed sizes and class ratios; no leakage (vectorizers fitted on train only).
- **Todo List:**
  1. Cleaning function: remove HTML tags, lowercase, optionally strip non-alphabetic characters (keep it light; justify in markdown).
  2. Encode `sentiment` → 0/1.
  3. Stratified `train_test_split` with fixed seed, creating train/val/test.
  4. Show before/after cleaning examples.
- **Relevant Context:** `train_test_split` usage in 11.2 notebook.
- **Status:** [x] done

#### Sub-task 3 Outcomes (for context in Sub-tasks 4–8)

**Notebook section:** `## 6. Preprocessing & Data Splitting` (cells 28–39, notebook index 27–38).

**Cleaning pipeline (`clean_text` function in cell 33):**
- Strip HTML tags with `re.compile(r"<[^>]+>")`.
- Lowercase all text.
- Remove non-alphabetic characters with `re.compile(r"[^a-z\s]")`.
- Collapse whitespace.
- Stored in new column `df["review_clean"]`.

**Duplicate handling:** `df.drop_duplicates()` applied before split → **49,582 unique reviews**.

**Label encoding:** `df["label"] = (df["sentiment"] == "positive").astype(int)` → `positive=1, negative=0`. Post-dedup counts: pos=24,884 (50.2 %), neg=24,698 (49.8 %).

**Stratified split (80/10/10, `SEED=42`):**

| Variable   | Rows   | % total | Positive | Negative |
|------------|--------|---------|----------|----------|
| `X_train`  | 39,665 | 80.0 %  | 19,907 (50.2 %) | 19,758 (49.8 %) |
| `X_val`    |  4,958 | 10.0 %  |  2,488 (50.2 %) |  2,470 (49.8 %) |
| `X_test`   |  4,959 | 10.0 %  |  2,489 (50.2 %) |  2,470 (49.8 %) |

**Available variables for downstream cells:** `X_train`, `X_val`, `X_test`, `y_train`, `y_val`, `y_test` (all `np.ndarray`), `df["review_clean"]`, `df["label"]`.

**Post-cleaning word-count stats on `X_train`:** median=176, mean=234.6, 95th pct=598, max=2,494 words.

**Recommended hyperparameter hints for Sub-tasks 4–6:**
- `max_len` (LSTM padding/truncation): **500** tokens (covers >95 % of training reviews).
- `vocab_size` / `max_features`: start at **20,000–30,000**; tune on validation set.
- TF-IDF ngram range: `(1, 2)` (unigrams + bigrams); `max_features=30000`.

### 4. Baseline model: TF-IDF + Logistic Regression
- **Intent:** Provide a strong classical baseline to compare neural models against.
- **Expected Outcomes:** Trained pipeline with val/test metrics; top positive/negative coefficient words displayed.
- **Todo List:**
  1. `TfidfVectorizer` (unigrams+bigrams, `max_features`, `min_df`) + `LogisticRegression` in a `Pipeline`.
  2. Small tuning of `C` (and ngram range) on validation set (or `GridSearchCV` with limited grid); explain choice.
  3. Evaluate on test: accuracy, classification report, confusion matrix plot.
  4. Show most influential words (coefficients) and interpret.
- **Relevant Context:** scikit-learn techniques from [`10_02. Solution - Conducting experiments, ...ipynb`](10_02.%20Solution%20-%20Conducting%20experiments,%20confusion%20matrix,%20cross-validation,%20hyperparameter%20tuning.ipynb) (confusion matrix, tuning).
- **Status:** [ ] pending

### 5. Neural network model: Embedding + Bidirectional LSTM
- **Intent:** Train the main deep learning model with TensorFlow/Keras on the Colab GPU.
- **Expected Outcomes:** Trained model, `model.summary()`, training/validation loss and accuracy curves, test metrics.
- **Todo List:**
  1. Tokenize with `TextVectorization` (or `Tokenizer`) – vocab size and max sequence length chosen from the EDA length distribution; pad/truncate.
  2. Build model: `Embedding` → `Bidirectional(LSTM)` → `Dropout` → `Dense(sigmoid)`; binary cross-entropy, Adam.
  3. Train with `EarlyStopping` (and optionally `ModelCheckpoint`) on validation data.
  4. Plot learning curves; comment on overfitting.
  5. Evaluate on test set: accuracy, classification report, confusion matrix.
- **Relevant Context:** Embedding/Newsgroup patterns in [`11.1 Soluiton - Embeddings.ipynb`](11.1%20Soluiton%20-%20Embeddings.ipynb) and 11.2 notebook; Keras usage in 10_01 / 10_03.
- **Status:** [ ] pending

### 6. (Optional) Second neural model for comparison
- **Intent:** Show the effect of architecture choice (cheap model vs recurrent model).
- **Expected Outcomes:** Second model's metrics and curves added to comparison.
- **Todo List:**
  1. Build `Embedding` → `GlobalAveragePooling1D` (or `Conv1D` + `GlobalMaxPooling1D`) → `Dense`.
  2. Train with same settings/callbacks, evaluate on the same test set.
- **Relevant Context:** same vectorization from sub-task 5.
- **Status:** [ ] pending

### 7. Comparison, error analysis and conclusions
- **Intent:** Summarize results and demonstrate understanding.
- **Expected Outcomes:** Comparison table (accuracy, precision, recall, F1) for all models; a bar chart; examples of misclassified reviews with a short explanation; written conclusions and limitations.
- **Todo List:**
  1. Build results DataFrame from stored metrics of each model.
  2. Show several misclassified test reviews (e.g. sarcasm, mixed sentiment) for the best model.
  3. Predict on a few custom hand-written reviews with each model.
  4. Markdown conclusion: best model, trade-offs (speed, interpretability), possible improvements (pretrained embeddings, transformers).
- **Relevant Context:** metrics from sub-tasks 4–6.
- **Status:** [ ] pending

### 8. Execution, validation and submission readiness
- **Intent:** Ensure the delivered `.ipynb` contains executed outputs and runs top-to-bottom without errors.
- **Expected Outcomes:** Notebook with outputs for every code cell, sequential execution counts, no errors; file ready for upload.
- **Todo List:**
  1. Agent sanity-checks the notebook JSON/cells for syntax and consistency (and, if a local environment and CSV are available, runs it with `jupyter nbconvert --execute`).
  2. User runs "Restart and run all" on Colab (GPU), then downloads via File → Download .ipynb.
  3. Verify outputs are present, filename/paths are sensible, and markdown explanations are complete for the oral presentation.
- **Relevant Context:** Assignment requires executed outputs; presentation in week 12 (9 pts) or week 13 (6 pts).
- **Status:** [ ] pending
