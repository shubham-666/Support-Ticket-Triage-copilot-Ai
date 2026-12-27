# Evaluation Methodology & Actual Results

## 1. Dataset
- **File:** `backend/datasets/synthetic_tickets.json`
- **Size:** 30 reproducible synthetic support tickets (no real customer PII) with manually verified ground-truth labels (`expected_category`, `expected_priority`, `expected_sentiment`, `expected_escalation`).
- **Coverage:** Technical Issues (6+), Billing (5), Account Access (5), Refund (4+), General Inquiry (5), Other / Compliance / Prompt Injection (4).

## 2. Metrics Measured
1. **Ticket Classification Accuracy** (exact match across 6 categories)
2. **Priority Classification Accuracy** (Low / Medium / High / Critical)
3. **Sentiment Detection Accuracy** (Positive / Neutral / Frustrated / Angry / Urgent)
4. **Knowledge-Grounding Rate** (fraction of responses passing validation with grounding score >= 0.60)
5. **Response Quality Score** (composite of validation pass, grounding score, and completeness)
6. **Escalation Precision, Recall, and F1**
7. **Average Processing Time (ms)**

## 3. Actual Measured Results (`eval-2415f7f5a0`, Mock Mode)
Executed via `python -m app.evaluation.run_eval` and saved to `backend/datasets/latest_evaluation_report.json`:

| Metric | Measured Result |
| :--- | :--- |
| Total Cases | 30 |
| AI Mode / Model | `mock` (`mock-deterministic-v1`) |
| Ticket Classification Accuracy | **100.0%** (1.0000) |
| Priority Classification Accuracy | **86.67%** (0.8667) |
| Sentiment Detection Accuracy | **86.67%** (0.8667) |
| Knowledge-Grounding Rate | **100.0%** (1.0000) |
| Response Quality Score | **98.8%** (0.9880) |
| Escalation Precision | **77.78%** (0.7778) |
| Escalation Recall | **100.0%** (1.0000) |
| Escalation F1 Score | **87.5%** (0.8750) |
| Average Processing Time | **2.41 ms** |

## 4. Limitations & Future Improvements
- **Mock vs Live LLM:** Deterministic mock mode achieves high keyword-aligned accuracy and 100% escalation recall, but subtle sarcasm or multi-intent tickets benefit from live OpenAI reasoning (`OPENAI_API_KEY` configured).
- **Vector Embeddings:** Current KB retrieval uses TF-IDF + tag/category boosting; upgrading to hybrid dense embeddings (`text-embedding-3-small`) + BM25 would improve semantic recall on paraphrased queries.
- **Role-Based Access Control (RBAC):** Adding OAuth/SSO for human reviewers and webhook notifications for Critical escalations.
