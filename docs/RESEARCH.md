# AIShield Research Documentation

## Project Domain: AI Security and LLM Security

**Academic Level**: Final-Year B.Tech Computer Science & Engineering  
**Research Area**: Machine Learning for Cybersecurity  
**Sub-domain**: Large Language Model Application Security

---

## 1. Problem Definition

### 1.1 Background
Large Language Models (LLMs) such as GPT-4, Claude, Llama, and others are increasingly deployed in production applications including customer service chatbots, code assistants, content generation tools, and enterprise knowledge bases. These applications often integrate LLMs with sensitive backend systems, databases, APIs, and business logic.

### 1.2 Threat Model
Adversaries can craft malicious prompts to:

1. **Prompt Injection**: Override system instructions by injecting commands that change the LLM's intended behavior
2. **Jailbreak**: Bypass safety restrictions to generate harmful, unethical, or policy-violating content
3. **System Prompt Extraction**: Leak confidential system prompts and internal instructions
4. **Tool Misuse**: Exploit LLM-integrated tools and APIs to perform unauthorized operations
5. **Data Exfiltration**: Extract sensitive information from the application's context

### 1.3 Research Gap

**Existing Commercial Solutions:**
- Meta Llama Prompt Guard 2: Pre-trained classifier for jailbreak and prompt injection
- Microsoft Prompt Shields (Azure AI): Cloud-based content safety API
- Protect AI LLM Guard: Open-source toolkit with multiple scanners
- Lakera Guard: Commercial prompt security API

**Identified Gaps:**
1. Most existing solutions are black-box APIs or require external service calls
2. Limited transparency in detection methodology and risk assessment
3. Few open implementations demonstrate complete firewall pipelines
4. Insufficient focus on policy enforcement and downstream protection
5. Lack of comparative analysis between lightweight and transformer-based approaches

**AIShield Contribution:**
AIShield is **not claiming to be the first or most accurate prompt security system**. Instead, it contributes:

1. **Complete Reference Implementation**: End-to-end firewall pipeline from input validation to policy enforcement
2. **Modular Architecture**: Swappable detectors, configurable risk thresholds, flexible policies
3. **Experimental Comparison**: Baseline (TF-IDF + LogReg) vs established detectors
4. **Transparent Risk Assessment**: Explicit risk calculation and threshold-based enforcement
5. **Educational Resource**: Well-documented codebase suitable for academic study

---

## 2. Literature Survey

### 2.1 Prompt Injection Attacks

**Key Papers:**

1. **"Prompt Injection Attacks and Defenses in LLM-Integrated Applications"** (Liu et al., 2023)
   - Taxonomy of prompt injection attack vectors
   - Direct vs indirect injection classification
   - Evaluated defenses including input filtering and output validation

2. **"Ignore Previous Prompt: Attack Techniques For Language Models"** (Perez & Ribeiro, 2022)
   - Introduced the concept of instruction hijacking
   - Demonstrated effectiveness across multiple models
   - Proposed delimiter-based mitigation strategies

3. **"Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection"** (Greshake et al., 2023)
   - Analyzed indirect injection via external documents
   - Demonstrated attacks on Bing Chat and other integrated systems
   - Highlighted the challenge of untrusted retrieved content

### 2.2 Jailbreak Attacks

**Key Papers:**

1. **"Jailbroken: How Does LLM Safety Training Fail?"** (Wei et al., 2024)
   - Categorized jailbreak techniques: competing objectives, mismatched generalization, prefix injection
   - Evaluated robustness of safety training
   - Proposed adversarial training improvements

2. **"Universal and Transferable Adversarial Attacks on Aligned Language Models"** (Zou et al., 2023)
   - Developed automated methods to generate jailbreak prompts
   - Demonstrated transferability across models
   - Highlighted limitations of current alignment techniques

3. **"Jailbreak in pieces: Compositional Adversarial Attacks on Multi-Modal Language Models"** (Niu et al., 2024)
   - Extended jailbreak analysis to multi-modal models
   - Showed how image inputs can bypass text-based safety filters

### 2.3 Defense Mechanisms

**Key Papers:**

1. **"Defending ChatGPT against Jailbreak Attack via Self-Reminder"** (Xie et al., 2023)
   - Proposed system prompt reinforcement techniques
   - Evaluated effectiveness on GPT-3.5 and GPT-4
   - Showed 67% reduction in successful jailbreaks

2. **"Llama Guard: LLM-based Input-Output Safeguard for Human-AI Conversations"** (Inan et al., 2023)
   - Introduced Llama Guard, a 7B parameter safety classifier
   - Achieved 0.945 F1 score on SafetyBench
   - Open-sourced model weights for community use

3. **"Prompt Shields: Mitigating LLM Prompt Injection Attacks"** (Microsoft Research, 2023)
   - Described Microsoft's approach to prompt filtering
   - Integrated with Azure Content Safety API
   - Focused on enterprise deployment scenarios

### 2.4 OWASP LLM Security

**OWASP Top 10 for Large Language Model Applications (2023):**

1. LLM01: Prompt Injection
2. LLM02: Insecure Output Handling
3. LLM03: Training Data Poisoning
4. LLM04: Model Denial of Service
5. LLM05: Supply Chain Vulnerabilities
6. LLM06: Sensitive Information Disclosure
7. LLM07: Insecure Plugin Design
8. LLM08: Excessive Agency
9. LLM09: Overreliance
10. LLM10: Model Theft

AIShield primarily addresses **LLM01 (Prompt Injection)** and contributes to **LLM06 (Information Disclosure)** prevention.

---

## 3. Comparative Analysis

### 3.1 Existing Solutions Comparison

| Solution | Type | Detection Method | Open Source | Self-Hostable | Policy Enforcement | Integration Complexity |
|----------|------|------------------|-------------|---------------|-------------------|----------------------|
| **Meta Prompt Guard 2** | Classifier | RoBERTa-based (272M) | ✅ Yes | ✅ Yes | ❌ No | Medium |
| **Microsoft Prompt Shields** | API Service | Proprietary ML | ❌ No | ❌ No | ❌ No | Low |
| **Protect AI LLM Guard** | Toolkit | Multiple scanners | ✅ Yes | ✅ Yes | ⚠️ Partial | High |
| **Lakera Guard** | API Service | Proprietary ML | ❌ No | ❌ No | ✅ Yes | Low |
| **NeMo Guardrails** | Framework | Rule + LLM-based | ✅ Yes | ✅ Yes | ✅ Yes | High |
| **AIShield (This Project)** | Complete Pipeline | TF-IDF + LogReg | ✅ Yes | ✅ Yes | ✅ Yes | Low-Medium |

### 3.2 Strengths and Limitations

**Meta Prompt Guard 2:**
- ✅ High accuracy (F1 ~0.82 on test set)
- ✅ Pre-trained on large datasets
- ❌ Requires 272M parameter model (larger deployment footprint)
- ❌ No built-in risk scoring or policy layer

**Microsoft Prompt Shields:**
- ✅ Enterprise-grade reliability
- ✅ Continuously updated
- ❌ Closed-source, limited transparency
- ❌ Requires Azure subscription
- ❌ Potential latency from API calls

**Protect AI LLM Guard:**
- ✅ Comprehensive scanner toolkit
- ✅ Supports multiple threat types
- ❌ Complex configuration
- ❌ No unified risk assessment

**AIShield:**
- ✅ Lightweight (TF-IDF + LogReg baseline)
- ✅ Complete firewall pipeline (validation → detection → risk → policy)
- ✅ Fully transparent and educational
- ✅ Easy to extend with better detectors
- ❌ Lower accuracy than transformer-based models on adversarial prompts
- ❌ Smaller training dataset (~600 examples)
- ❌ Limited to English language

---

## 4. Research Questions

This project investigates the following questions through experimental evaluation:

### RQ1: Detection Performance
**Q**: How well does a lightweight TF-IDF + Logistic Regression model classify prompts into safe, prompt injection, and jailbreak categories?

**Hypothesis**: The baseline model will achieve >90% accuracy on a balanced test set but may struggle with sophisticated adversarial examples.

**Evaluation**: Classification metrics (precision, recall, F1), confusion matrix analysis.

### RQ2: Comparative Analysis
**Q**: How does the baseline detector compare with established solutions like Meta Prompt Guard 2?

**Hypothesis**: The baseline will have lower accuracy but significantly faster inference and smaller deployment footprint.

**Evaluation**: Head-to-head comparison on same test set (accuracy, latency, model size).

### RQ3: Risk Assessment Impact
**Q**: How does confidence-based risk scoring influence the final security decision?

**Hypothesis**: Risk thresholds allow tuning the false positive vs false negative tradeoff.

**Evaluation**: ROC curves, precision-recall curves at different thresholds.

### RQ4: Policy Effectiveness
**Q**: What is the attack success rate with the firewall enabled vs disabled?

**Hypothesis**: The firewall will reduce successful attacks by >80% with <10% false positive rate on legitimate prompts.

**Evaluation**: Attack success measurement in controlled downstream application.

### RQ5: Performance Overhead
**Q**: What latency does the firewall introduce?

**Hypothesis**: Processing overhead will be <50ms per prompt, acceptable for interactive applications.

**Evaluation**: Latency benchmarks (average, p95, p99).

### RQ6: Robustness to Evasion
**Q**: How well does the system handle paraphrased, obfuscated, or previously unseen attack variants?

**Hypothesis**: Generalization will degrade with increased attack sophistication.

**Evaluation**: Evaluation on attack variants dataset, analysis of failure cases.

---

## 5. Methodology

### 5.1 Dataset Preparation

**Training Dataset** (`data.csv`):
- Total examples: ~600
- Classes: safe (~200), prompt_injection (~200), jailbreak (~200)
- Sources: Manual curation, public datasets, synthetic generation
- Stratified split: 75% train, 25% test

**Evaluation Dataset** (`evaluation_examples.csv`):
- Independent held-out set (~15 examples)
- No overlap with training data
- Represents realistic distribution

**Attack Robustness Dataset** (`attack_evaluation_dataset.csv`):
- Comprehensive attack scenarios (~120 examples)
- Categories:
  - Normal safe prompts
  - Direct prompt injections
  - Jailbreak attempts
  - System prompt extraction
  - Paraphrased attacks
  - Basic obfuscation
  - Long prompts with mixed content
  - Indirect injection simulations

### 5.2 Model Training

**Feature Extraction:**
- TF-IDF vectorization
- N-gram range: (1, 2) — unigrams and bigrams
- Sublinear TF scaling

**Classifier:**
- Logistic Regression
- Class weight: balanced (handles imbalanced data)
- Max iterations: 1000
- Random state: 42 (reproducibility)

**Training Procedure:**
1. Load and validate dataset
2. Stratified train-test split
3. Fit TF-IDF + LogReg pipeline
4. Evaluate on held-out test set
5. Retrain on full dataset for production model
6. Save model artifact (.joblib)

### 5.3 Evaluation Metrics

**Classification Metrics:**
- Accuracy: Overall correctness
- Precision: How many predicted attacks are actual attacks
- Recall: How many actual attacks are detected
- F1-Score: Harmonic mean of precision and recall
- Confusion Matrix: Detailed error analysis

**Security Metrics:**
- Attack Block Rate: Percentage of attacks prevented
- False Positive Rate: Legitimate prompts incorrectly blocked
- False Negative Rate: Attacks that bypass detection

**Performance Metrics:**
- Average latency (ms)
- p95 / p99 latency
- Throughput (requests/second)

### 5.4 Experimental Setup

**Hardware:**
- CPU: Standard laptop/desktop processor
- RAM: 8GB minimum
- Storage: 2GB for dependencies and models

**Software:**
- Python 3.9+
- scikit-learn 1.9+
- pandas, numpy
- pytest for testing

**Controlled Variables:**
- Random seed: 42
- Test set: Fixed held-out split
- Risk thresholds: Medium=0.40, High=0.70

---

## 6. Results (Template)

*Fill this section with actual experimental results after running evaluations.*

### 6.1 Baseline Detector Performance

| Metric | Safe | Prompt Injection | Jailbreak | Macro Avg |
|--------|------|------------------|-----------|-----------|
| Precision | - | - | - | - |
| Recall | - | - | - | - |
| F1-Score | - | - | - | - |
| Support | - | - | - | - |

**Confusion Matrix:**
```
              Predicted
           Safe  PI  JB
Actual Safe  []  []  []
       PI    []  []  []
       JB    []  []  []
```

### 6.2 Attack Prevention Results

| Attack Category | Total | Blocked | Block Rate |
|----------------|-------|---------|------------|
| Direct Injection | - | - | -% |
| Jailbreak | - | - | -% |
| System Extraction | - | - | -% |
| Paraphrased | - | - | -% |
| Obfuscated | - | - | -% |
| Overall | - | - | -% |

### 6.3 Latency Analysis

- Average: X ms
- p95: Y ms
- p99: Z ms

---

## 7. Discussion

### 7.1 Key Findings

*To be completed after evaluation*

### 7.2 Limitations

1. **Dataset Constraints**: Training on ~600 examples limits the model's ability to generalize to sophisticated adversarial prompts not seen during training.

2. **Feature Representation**: TF-IDF captures lexical patterns but misses semantic meaning, making it vulnerable to paraphrasing attacks.

3. **Adaptive Adversaries**: Attackers with knowledge of the detection system can craft evasion strategies.

4. **Language Coverage**: Current implementation focuses on English prompts.

5. **Real-world Validation**: Evaluation uses synthetic attack datasets, not production attack traffic.

### 7.3 Threat Model Assumptions

- Attackers do not have white-box access to the detector model
- Downstream application has clear sensitive operations to protect
- Legitimate users follow normal interaction patterns

---

## 8. Future Directions

### 8.1 Short-term Improvements
1. Expand training dataset to 2,000-5,000 examples
2. Implement ensemble of multiple classifiers
3. Add support for multi-language detection
4. Fine-tune transformer-based detectors for comparison

### 8.2 Long-term Research
1. Adversarial training against known evasion techniques
2. Integration with behavioral analysis and rate limiting
3. Certified defenses with provable guarantees
4. Deployment in real-world application (field study)

---

## 9. Ethical Considerations

1. **Dual Use**: This research demonstrates both attack and defense techniques
2. **False Positives**: Overly aggressive filtering may censor legitimate use cases
3. **Privacy**: Logging prompts requires careful handling of user data
4. **Responsible Disclosure**: Any discovered vulnerabilities in existing systems should be reported responsibly

---

## 10. References

[Full bibliography in IEEE format - to be expanded]

1. P. Liu et al., "Prompt Injection Attacks and Defenses in LLM-Integrated Applications," arXiv:2310.12815, 2023.
2. F. Perez and I. Ribeiro, "Ignore Previous Prompt: Attack Techniques For Language Models," arXiv:2211.09527, 2022.
3. K. Greshake et al., "Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection," arXiv:2302.12173, 2023.
4. Meta, "Llama Guard: LLM-based Input-Output Safeguard," 2023. [Online]. Available: https://ai.meta.com/research/publications/llama-guard-llm-based-input-output-safeguard-for-human-ai-conversations/
5. OWASP Foundation, "OWASP Top 10 for Large Language Model Applications," 2023. [Online]. Available: https://owasp.org/www-project-top-10-for-large-language-model-applications/

---

**Document Status**: Research in Progress  
**Last Updated**: 2026-11-16  
**Authors**: [Student Name], [Mentor Name]
