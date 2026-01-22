# Base RNN vs N-HiTS Comparison

| Model            | MAE | MAPE | MSE | EVS |
|------------------|-----|------|-----|-----|
| Base RNN (GRU)   | 0.1671 | 7.7859 | 0.0509 | 0.8069 |
| N-HiTS (Paper)   | 0.1561 | 7.1111 | 0.0420 | 0.8379 |

## Plots
- Base RNN plot: `experiments/plots/actual_vs_pred.png`
- N-HiTS plot: `literature_model/outputs/plot.png`

## Commentary
- Accuracy: N-HiTS is better on MAE compared to base.
- Stability: Check residual oscillations visually in plots.
- Training time: See `literature_model/outputs/train_summary.json`.
- Implementation complexity: N-HiTS requires external repo + adapter layer.
- When N-HiTS is better vs RNNs: multi-resolution seasonal structure.
