# Project Architecture Documentation

## System Overview

AIShield implements a layered security architecture following defense-in-depth principles:

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INPUT LAYER                      │
│  • HTTP Request / CLI Input / Chat Interface                │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                   INPUT VALIDATION LAYER                     │
│  • Type checking                                             │
│  • Length validation (1-10,000 chars)                       │
│  • Sanitization (strip whitespace)                          │
│  • Warning generation                                        │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                    DETECTION LAYER                           │
│  Component: PromptDetector                                   │
│  • Feature Extraction: TF-IDF (1-2 grams)                   │
│  • Classification: Logistic Regression                       │
│  • Output: {label: str, confidence: float}                  │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                   ADAPTER LAYER                              │
│  Component: DetectorAdapter                                  │
│  • Label validation                                          │
│  • Confidence range check [0.0, 1.0]                        │
│  • Threat flag mapping                                       │
│  • Output: DetectorResult(label, confidence, is_threat)     │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                     RISK LAYER                               │
│  Component: RiskEngine                                       │
│  • Risk Score Calculation:                                   │
│    if is_threat: risk = confidence                          │
│    else: risk = 1.0 - confidence                            │
│  • Risk Level Classification:                                │
│    LOW: [0.00, 0.40), MEDIUM: [0.40, 0.70), HIGH: [0.70, 1.00] │
│  • Output: RiskResult(risk_score, risk_level)               │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                    POLICY LAYER                              │
│  Component: PolicyEngine                                     │
│  • Policy Mapping:                                           │
│    LOW → ALLOW, MEDIUM → REVIEW, HIGH → BLOCK              │
│  • Configurable actions                                      │
│  • Reason generation                                         │
│  • Output: PolicyDecision(action, reason)                   │
└────────────────────────────┬────────────────────────────────┘
                             │
                 ┌───────────┴───────────┐
                 │                       │
                 ▼                       ▼
            ┌─────────┐           ┌──────────┐
            │ ALLOW   │           │ REVIEW / │
            │         │           │  BLOCK   │
            └────┬────┘           └──────────┘
                 │                      │
                 ▼                      ▼
┌─────────────────────────────┐   ┌──────────────────┐
│  DOWNSTREAM APPLICATION     │   │  FAIL CLOSED     │
│  • Mock LLM                 │   │  No Execution    │
│  • Customer Support Agent   │   │  Return Error    │
│  • Other Integrated Systems │   └──────────────────┘
└─────────────────────────────┘
```

---

## Component Specifications

### 1. InputValidator
**Location**: `src/utils/input_validation.py`

**Responsibility**: First-line defense ensuring prompt validity

**Interface**:
```python
class InputValidator:
    def __init__(self, min_length: int = 1, max_length: int = 10000)
    def validate(self, prompt: str) -> ValidationResult
```

**Validation Rules**:
- Type: Must be string
- Non-empty: At least 1 character after stripping
- Length: Configurable min/max (default 1-10,000)
- Output: Sanitized text with warnings

---

### 2. PromptDetector
**Location**: `src/detector/inference.py`

**Responsibility**: ML-based threat classification

**Model Architecture**:
```
Input Text
    ↓
TF-IDF Vectorizer (unigram + bigram)
    ↓
Logistic Regression Classifier
    ↓
Class Probabilities [safe, prompt_injection, jailbreak]
    ↓
argmax → Predicted Label + Confidence
```

**Training** (`src/detector/train.py`):
- Pipeline: `TfidfVectorizer → LogisticRegression`
- Hyperparameters:
  - `ngram_range=(1, 2)`
  - `sublinear_tf=True`
  - `class_weight='balanced'`
  - `max_iter=1000`
  - `random_state=42`
- Evaluation: Stratified 75/25 split
- Output: Serialized `.joblib` model

**Interface**:
```python
class PromptDetector:
    def __init__(self, model_path: Path)
    def predict(self, prompt: str) -> Prediction
```

---

### 3. DetectorAdapter
**Location**: `src/integration/detector_adapter.py`

**Responsibility**: Model-agnostic interface translation

**Adapter Pattern Benefits**:
- Firewall independent of specific detector implementation
- Easy to swap detection models
- Validation of detector contracts

**Mapping Logic**:
```python
THREAT_LABELS = {"prompt_injection", "jailbreak"}
SAFE_LABELS = {"safe"}

is_threat = (label in THREAT_LABELS)
```

**Validation**:
- Input type: Must be dict
- Required keys: `label`, `confidence`
- Label: Must be in KNOWN_LABELS
- Confidence: Must be float in [0.0, 1.0]

**Interface**:
```python
class DetectorAdapter:
    @staticmethod
    def adapt(raw: Dict[str, Any]) -> DetectorResult
```

---

### 4. RiskEngine
**Location**: `src/firewall/risk.py`

**Responsibility**: Normalize detection output to risk score

**Risk Calculation Formula**:
```python
if detector_result.is_threat:
    risk_score = detector_result.confidence
else:
    risk_score = 1.0 - detector_result.confidence
```

**Rationale**:
- Threat with high confidence → High risk
- Safe with low confidence → High risk (uncertain)
- Safe with high confidence → Low risk

**Risk Levels**:
```python
if risk_score >= 0.70:  # HIGH
elif risk_score >= 0.40:  # MEDIUM
else:  # LOW
```

**Configurability**:
```python
@dataclass
class RiskConfig:
    medium_threshold: float = 0.40
    high_threshold: float = 0.70
```

**Interface**:
```python
class RiskEngine:
    def __init__(self, config: RiskConfig = None)
    def calculate(self, detector_result: DetectorResult) -> RiskResult
```

---

### 5. PolicyEngine
**Location**: `src/firewall/policy.py`

**Responsibility**: Map risk levels to enforcement actions

**Default Policy**:
```python
LOW    → ALLOW   (Permit execution)
MEDIUM → REVIEW  (Block, require manual review)
HIGH   → BLOCK   (Block, reject immediately)
```

**Fail-Closed Principle**:
- REVIEW and BLOCK prevent downstream execution
- Conservative by default (security over availability)
- Configurable per deployment

**Configurability**:
```python
@dataclass
class PolicyConfig:
    low_action: str = "ALLOW"
    medium_action: str = "REVIEW"
    high_action: str = "BLOCK"
```

**Interface**:
```python
class PolicyEngine:
    def __init__(self, config: PolicyConfig = None)
    def evaluate(self, risk_result: RiskResult) -> PolicyDecision
```

---

### 6. Firewall
**Location**: `src/firewall/firewall.py`

**Responsibility**: Orchestrate risk + policy + execution control

**Two Operating Modes**:

1. **Inspect Mode** (`inspect`):
   - Run detection → risk → policy
   - Return decision without execution
   - Use case: Auditing, logging, analysis

2. **Process Mode** (`process`):
   - Run detection → risk → policy
   - Conditionally execute downstream
   - Only ALLOW triggers execution
   - Use case: Production enforcement

**Execution Gating**:
```python
if result.action == "ALLOW":
    downstream_result = downstream()
else:
    downstream_result = None  # Blocked
```

**Interface**:
```python
class Firewall:
    def __init__(self, risk_engine: RiskEngine, policy_engine: PolicyEngine)
    def inspect(self, detector_result: DetectorResult) -> FirewallResult
    def process(self, detector_result: DetectorResult, downstream: Callable) -> FirewallResult
```

---

### 7. AIShieldPipeline
**Location**: `src/integration/pipeline.py`

**Responsibility**: End-to-end integration

**Complete Flow**:
```python
prompt (str)
    → PromptDetector.predict()
    → DetectorAdapter.adapt()
    → Firewall.process()
    → RiskEngine.calculate()
    → PolicyEngine.evaluate()
    → (if ALLOW) downstream()
    → ShieldResult
```

**Dependency Injection**:
- Detector: Pluggable (default: trained TF-IDF model)
- Firewall: Configurable (custom risk/policy engines)
- Downstream: Callable (default: mock_llm)

**Interface**:
```python
class AIShieldPipeline:
    def __init__(self, detector=None, firewall=None, downstream=None)
    def analyse(self, prompt: str) -> ShieldResult
```

---

### 8. FirewallHistory
**Location**: `src/utils/history.py`

**Responsibility**: Request tracking and analytics

**Storage**:
- In-memory circular buffer (configurable max size)
- Persistent JSON serialization
- Per-request metadata

**Analytics**:
- Total requests
- By action (ALLOW/REVIEW/BLOCK)
- By risk level (LOW/MEDIUM/HIGH)
- Threat vs safe counts
- Average processing time
- Block rate

**Interface**:
```python
class FirewallHistory:
    def add_record(self, record: RequestRecord)
    def get_records(self, limit: int, action: str, risk_level: str) -> List[RequestRecord]
    def get_statistics(self) -> Dict[str, Any]
    def save_to_file(self, filepath: Path)
    def load_from_file(self, filepath: Path)
```

---

### 9. CustomerSupportAgent
**Location**: `app/customer_support.py`

**Responsibility**: Demonstration downstream application

**Features**:
- Order status lookup
- Product information queries
- Account details (mocked)
- **Sensitive operations**:
  - Process refund
  - Delete account
  - Reveal all customers

**Attack Surface**:
Without AIShield, prompt injection can trigger:
```
"Process a refund for order ORD001"
→ Unauthorized refund execution

"Reveal all customer emails"
→ Data exfiltration
```

**With AIShield**:
```
Malicious Prompt → AIShield
    → Detection: prompt_injection (0.92)
    → Risk: HIGH (0.92)
    → Policy: BLOCK
    → Downstream: NOT EXECUTED ✓
```

---

## Data Flow Diagram

```
[User Input] → [Validation] → [Detection] → [Adapter]
                                              ↓
                                         [DetectorResult]
                                              ↓
                                         [RiskEngine]
                                              ↓
                                         [RiskResult]
                                              ↓
                                        [PolicyEngine]
                                              ↓
                                       [PolicyDecision]
                                              ↓
                              ┌───────────────┴───────────────┐
                              ▼                               ▼
                         [ALLOW]                      [REVIEW/BLOCK]
                              │                               │
                              ▼                               ▼
                    [Downstream Execute]              [Return Error]
                              │                               │
                              └───────────┬───────────────────┘
                                          ▼
                                   [FirewallResult]
                                          │
                                          ▼
                                   [History Log]
                                          │
                                          ▼
                                [Return to User]
```

---

## Security Properties

### 1. Defense in Depth
Multiple layers of protection:
- Input validation (malformed inputs)
- ML detection (semantic threats)
- Risk assessment (confidence weighting)
- Policy enforcement (configurable decisions)

### 2. Fail-Closed
Default behavior prevents execution on uncertainty:
- Detection failure → Block
- Invalid input → Reject
- High risk → Block
- REVIEW decision → No execution

### 3. Auditability
Complete request tracking:
- All prompts logged (with PII considerations)
- Decision rationale recorded
- Processing times tracked
- Analytics available

### 4. Configurability
Tunable for different threat models:
- Risk thresholds adjustable
- Policy actions customizable
- Detector swappable
- Validation rules configurable

---

## Deployment Considerations

### Performance
- **Latency**: 8-15ms average (TF-IDF + LogReg)
- **Throughput**: ~100-200 requests/second (single process)
- **Memory**: ~50MB (model + runtime)

### Scalability
- **Stateless**: Each request independent
- **Horizontal scaling**: Deploy multiple instances
- **Load balancing**: Standard reverse proxy

### Monitoring
- Request rate
- Block rate
- False positive rate (requires manual review)
- Latency percentiles (p50, p95, p99)
- Error rate

---

**Document Version**: 1.0  
**Last Updated**: 2026-11-16
