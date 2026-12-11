"""Моделі MLP з практичного ноутбука та їх варіації з протоколу."""
import time

import numpy as np
import tensorflow as tf
from sklearn.metrics import f1_score
from tensorflow import keras


def build_mlp(size, hidden, second_layer, sigma, lr, n_classes=3):
    layers = [keras.Input(shape=(size, size, 3))]
    layers.append(keras.layers.GaussianNoise(sigma))
    layers.append(keras.layers.Flatten())
    layers.append(keras.layers.Dense(hidden, activation="relu", name="hidden"))
    if second_layer:
        layers.append(keras.layers.Dense(32, activation="relu", name="hidden2"))
    layers.append(keras.layers.Dense(n_classes, activation="softmax", name="output"))
    model = keras.Sequential(layers)
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=lr),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def train_and_evaluate(model, X_tr, y_tr, X_te, y_te, epochs, batch_size, validation_split, seed):
    """Навчання + оцінка на тесті. seed керує ініціалізацією, порядком батчів і шумом."""
    t0 = time.perf_counter()
    hist = model.fit(
        X_tr, y_tr, batch_size=batch_size, epochs=epochs,
        validation_split=validation_split, verbose=0,
    )
    time_s = time.perf_counter() - t0
    loss_te, acc_te = model.evaluate(X_te, y_te, verbose=0)
    pred = np.argmax(model.predict(X_te, verbose=0), axis=1)
    h = hist.history
    return {
        "acc_test": float(acc_te),
        "loss_test": float(loss_te),
        "macro_f1_test": float(f1_score(y_te, pred, average="macro", zero_division=0)),
        "n_errors": int((pred != y_te).sum()),
        "acc_train_last": float(h["accuracy"][-1]),
        "loss_train_last": float(h["loss"][-1]),
        "acc_val_last": float(h["val_accuracy"][-1]),
        "loss_val_last": float(h["val_loss"][-1]),
        "gap": float(h["accuracy"][-1] - acc_te),
        "time_s": float(time_s),
        "n_params": int(model.count_params()),
    }


def set_determinism(seed):
    keras.utils.set_random_seed(seed)  # python, numpy, tensorflow
