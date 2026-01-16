# Base RNN vs N-HiTS Comparison

| Model            | MAE | MAPE | MSE | EVS |
|------------------|-----|------|-----|-----|
| Base RNN (GRU)   | 0.1623 | 7.2222 | 0.0472 | 0.8157 |
| N-HiTS (Paper)   | 1.2554 | 41.9050 | 1.5759 | 1.0000 |

## Plots
- Base RNN plot: `experiments/plots/actual_vs_pred.png`
- N-HiTS plot: `literature_model/outputs/plot.png`

## Commentary
- Accuracy: N-HiTS is worse on MAE compared to base.
- Stability: Check residual oscillations visually in plots.
- Training time: See `literature_model/outputs/train_summary.json`.
- Implementation complexity: N-HiTS requires external repo + adapter layer.
- When N-HiTS is better vs RNNs: multi-resolution seasonal structure.
