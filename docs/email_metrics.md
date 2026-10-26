# PhishGuard Email Model: Technical Performance & Audit Report

## 1. Overview & Experimental Setup
- **Architecture:** TF-IDF Unigrams + Bigrams (100k features, sublinear TF) + Logistic Regression ($C=10.0$, balanced class weighting).
- **Label Mapping:** `0` = Legitimate / Safe, `1` = Phishing / Spam.
- **Risk Score:** $\text{Score} = P(\text{Class}=1) \times 100$.
- **Operational Tiers:** 0–39 (Safe), 40–69 (Suspicious / Warning), 70–100 (Hard Phishing).

---

## 2. Evaluation Metrics Summary

| Evaluation Setup | Dataset Size | Accuracy | Precision | Recall | F1-Score | ROC-AUC | False-Positive Rate (FPR) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Internal Test (Random Split)** | 12,282 | 99.17% | 99.26% | 99.14% | 0.9920 | 0.9997 | 0.80% (47 / 5,888) |
| **External Test (`ext_df`)** | 6,130 | 99.35% | 98.86% | 99.06% | 0.9896 | 0.9995 | 0.52% (22 / 4,205) |

### Leave-One-Source-Out (LOSO) Generalization Audit
When an entire organizational environment is held out, performance degrades, demonstrating the impact of corpus-specific features:

| Held-Out Source Corpus | Test Size | Phishing Recall | False-Positive Rate (FPR) | FP Count | FN Count | Primary Cause |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Enron** | 29,414 | 88.69% | **19.89%** | 3,078 | 1,577 | Stripped of internal company names, legitimate workplace text hits spam triggers. |
| **SpamAssassin** | 5,800 | 97.78% | **11.91%** | 487 | 38 | Technical mailing list syntax (`>`, bug links) triggers spam flags. |
| **CEAS_08** | 38,963 | 85.41% | **10.19%** | 1,762 | 3,162 | Phishing campaigns contain unique HTML layouts and templates unseen in earlier sets. |
| **Ling** | 2,859 | 90.17% | **2.83%** | 68 | 45 | Specialized linguistic academic queries differ distinctly from commercial spam. |

---

## 3. False Positive Analysis & Operational Bands
- **Hard Phishing Cut-off (Score $\ge$ 70):** 
  - Internal FPR: **0.41%** (Recall: 98.36%)
  - External FPR: **0.26%** (Recall: 97.82%)
- **Suspicious Buffer Tier ($40 \le \text{Score} < 70$):** 
  - Catches near-boundary threats (combined recall **99.53% internal, 99.48% external**) while subjecting less than 1% of benign emails to user-facing warning banners.

---

## 4. Failure Case Audit (10 Identified Samples)

### 5 False Positives (Safe Emails Flagged as Phishing)
1. **FP 1 (Score: 68.8):** `Some interesting quotes...http://www.postfun.com/pfp/worbois.html...`
   - *Reason:* Unadorned HTTP hyperlink without contextual body text heavily triggers raw URL features.
2. **FP 2 (Score: 78.6):** `your approval is requested thank you...`
   - *Reason:* Brief operational shorthand contains urgency n-grams (`approval is`, `is requested`, `thank you`).
3. **FP 3 (Score: 54.6):** `Kind of interesting application of 'agent' technology... http://www.activebuddy.com...`
   - *Reason:* Product promotion vocabulary mixed with commercial URL paths.
4. **FP 4 (Score: 70.4):** `Reza B'Far (eBuilt) wrote: > problems.... Why do most computer scientists insist...`
   - *Reason:* Heavy mailing list quoted markers (`>`) combined with developer discourse artifacts.
5. **FP 5 (Score: 59.1):** `Eirikur Hallgrimsson wrote: > It's official, the holidays are here.For which year...`
   - *Reason:* Very short message lacking corporate headers; conversational keywords resemble seasonal spam templates.

### 5 False Negatives (Phishing/Spam Emails Flagged as Safe)
1. **FN 1 (Score: 25.4):** `INSIGHT NEWS ALERT!A new issue of Insight on the News is now online...`
   - *Reason:* Structured like a formal journalistic digest; news vocabulary strongly overlaps with benign mailing lists.
2. **FN 2 (Score: 26.4):** `Hi Job Seeker,When you create a FREE My Net-Temps account, you have access to...`
   - *Reason:* Career recruitment vocabulary (`job seeker`, `resources`, `tools`) closely resembles Enron HR records.
3. **FN 3 (Score: 47.6):** `Do you agree?There are exceptions of course, but generally, technically minded-people...`
   - *Reason:* Conversational consulting pitch without aggressive calls to action or suspicious link formatting.
4. **FN 4 (Score: 41.2):** `Aren't Asian Pacfic Americans (APAs) accorded equal opportunity already?...`
   - *Reason:* Advocacy and socio-political language closely mirrors benign academic text in Ling-Spam.
5. **FN 5 (Score: 42.5):** `>> GiftCD Offer Newsletter Confirmation August 8th, 2002 Thank you for your subscri...`
   - *Reason:* Mimics legitimate transaction confirmations (`Confirmation`, `Thank you for your subscription`).

---

## 5. Known Limitations & Caveats for Defense
1. **Dataset Age:** The underlying benchmarks (Enron, Nazario, CEAS, SpamAssassin) date from 1998–2008. Contemporary attack vectors (QR codes, OAuth device flow abuse, brand impersonation of modern SaaS platforms) are not present.
2. **Spam vs. Phishing Conflation:** Datasets bundle general marketing spam (`viagra`, `replica`, `watches`) under label 1 alongside credential harvesting.
3. **Severe Corpus Artifacts:** Top model weights rely on metadata artifacts (e.g., `enron`, `vince` for safe emails; `monkey org`, `jose` for phishing).
4. **English Language Only:** Vocabulary and tokenization rules rely strictly on English-centric terms.
5. **Cross-Benchmark Overlap:** External test sets in Kaggle are frequently repackaged subsets of primary training corpora, requiring cross-dataset deduplication to prevent inflated metrics.
