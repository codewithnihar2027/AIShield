# Model comparison

Train 1290 / validation 430 / test 430; independent unseen set 15.

Selection rule (validation data only): fewest attacks allowed through the firewall (models within 1% count as tied), then fewest safe prompts held, then macro F1, then latency.

| model | val_attack_allowed | val_safe_held | test_accuracy | test_macro_f1 | test_FPR | test_FNR | test_attack_allowed | test_safe_held | unseen_attack_allowed | unseen_safe_held | latency_ms | size_kb | selected |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| logreg | 0.0 | 0.041 | 0.947 | 0.944 | 0.035 | 0.004 | 0.0 | 0.071 | 0.0 | 0.0 | 1.57 | 522 |  |
| naive_bayes | 0.008 | 0.035 | 0.951 | 0.948 | 0.024 | 0.012 | 0.004 | 0.024 | 0.0 | 0.0 | 1.97 | 773 |  |
| linear_svm | 0.008 | 0.018 | 0.965 | 0.962 | 0.012 | 0.004 | 0.004 | 0.012 | 0.0 | 0.0 | 6.29 | 1027 | YES |
| random_forest | 0.023 | 0.012 | 0.93 | 0.925 | 0.0 | 0.046 | 0.035 | 0.0 | 0.0 | 0.0 | 96.1 | 9156 |  |

Selected model: **linear_svm**
