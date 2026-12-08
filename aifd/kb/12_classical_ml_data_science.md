---
title: Classical Machine Learning and Data Science
tags: [machine learning, classical ml, data science, forecasting, recommendation, xgboost, scikit-learn, statistics]
audience: [fda, fde]
---

## When classical ML beats LLMs
- Structured/tabular prediction (churn, fraud, credit risk, demand, pricing, propensity) — gradient-boosted trees usually win on accuracy, cost, latency and explainability.
- High-volume, low-latency scoring; strict explainability or regulatory requirements; numeric forecasting.
- LLMs complement classical ML: feature extraction from text, labelling data, explaining predictions, natural-language interfaces to models.

## Algorithms
- Regression: linear/ridge/lasso, GLMs. Classification: logistic regression, decision trees, random forests, gradient boosting (XGBoost, LightGBM, CatBoost), SVMs, k-NN, naive Bayes.
- Unsupervised: k-means, DBSCAN/HDBSCAN, hierarchical clustering, PCA, UMAP/t-SNE, anomaly detection (Isolation Forest, autoencoders).
- Time series: ARIMA/SARIMA, exponential smoothing, Prophet, gradient boosting with lag features, deep models (N-BEATS, TFT), foundation models (TimesFM, Chronos).
- Recommendation: collaborative filtering, matrix factorisation, two-tower retrieval + ranking, sequential/transformer recommenders.
- Causal inference & experimentation: A/B tests, uplift modelling, difference-in-differences, propensity scoring.

## Workflow
1. Frame the problem and the decision it supports; define the target and metric.
2. Data audit: leakage, missingness, class imbalance, time ordering.
3. Feature engineering; train/validation/test split (time-based for temporal data); cross-validation.
4. Baseline → stronger models → hyperparameter tuning (Optuna).
5. Evaluate: accuracy, precision/recall/F1, ROC-AUC, PR-AUC, log loss, calibration; regression MAE/RMSE/MAPE; business cost-weighted metrics.
6. Explain: SHAP, permutation importance, partial dependence; fairness checks.
7. Deploy, monitor drift, retrain.

## Tooling
- Python: pandas, Polars, NumPy, scikit-learn, XGBoost/LightGBM/CatBoost, statsmodels, PyTorch, TensorFlow/Keras, JAX.
- AutoML: H2O, AutoGluon, Vertex AutoML, SageMaker Autopilot, Azure AutoML, DataRobot.
