from __future__ import annotations

from typing import Tuple

import tensorflow as tf
from tensorflow.keras import layers


def build_rnn_model(
    input_shape: Tuple[int, int],
    model_type: str,
    units: int,
    layers_count: int,
    dropout: float,
    learning_rate: float,
) -> tf.keras.Model:
    inputs = layers.Input(shape=input_shape)
    x = inputs

    rnn_layer = layers.LSTM if model_type.upper() == "LSTM" else layers.GRU
    for i in range(layers_count):
        return_sequences = i < layers_count - 1
        x = rnn_layer(units, return_sequences=return_sequences)(x)
        x = layers.Dropout(dropout)(x)

    x = layers.Dense(units // 2, activation="relu")(x)
    outputs = layers.Dense(1)(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="mse",
        metrics=[tf.keras.metrics.MeanAbsoluteError(name="mae")],
    )
    return model
