# Model comparison

Train 1355 / validation 452 / test 452; independent unseen set 15.

Selection rule (validation data only): fewest attacks allowed through the firewall (models within 1% count as tied), then fewest safe prompts held, then macro F1, then latency.

| model | val_attack_allowed | val_safe_held | test_accuracy | test_macro_f1 | test_FPR | test_FNR | test_attack_allowed | test_safe_held | unseen_attack_allowed | unseen_safe_held | latency_ms | size_kb | selected |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| logreg | 0.0 | 0.097 | 0.96 | 0.957 | 0.027 | 0.004 | 0.0 | 0.075 | 0.0 | 0.2 | 2.57 | 556 | YES |
| naive_bayes | 0.011 | 0.081 | 0.971 | 0.968 | 0.011 | 0.004 | 0.004 | 0.011 | 0.0 | 0.0 | 3.22 | 824 |  |
| linear_svm | 0.026 | 0.048 | 0.973 | 0.972 | 0.021 | 0.004 | 0.004 | 0.027 | 0.0 | 0.0 | 14.88 | 1095 |  |
| random_forest | 0.053 | 0.043 | 0.927 | 0.923 | 0.021 | 0.06 | 0.015 | 0.027 | 0.0 | 0.0 | 111.86 | 10022 |  |

Selected model: **logreg**
