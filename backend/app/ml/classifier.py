"""Neural-network architecture for document classification."""

import tensorflow as tf


def build_classifier(
    vectorizer: tf.keras.layers.TextVectorization,
    number_of_classes: int,
) -> tf.keras.Model:
    """Build a text classifier that accepts raw strings."""
    inputs = tf.keras.Input(shape=(), dtype=tf.string, name="document_text")
    tokens = vectorizer(inputs)
    embeddings = tf.keras.layers.Embedding(
        input_dim=vectorizer.vocabulary_size(),
        output_dim=64,
        mask_zero=True,
        name="token_embeddings",
    )(tokens)
    pooled = tf.keras.layers.GlobalAveragePooling1D()(embeddings)
    hidden = tf.keras.layers.Dense(64, activation="relu")(pooled)
    hidden = tf.keras.layers.Dropout(0.3)(hidden)
    outputs = tf.keras.layers.Dense(
        number_of_classes,
        activation="softmax",
        name="category_probabilities",
    )(hidden)

    model = tf.keras.Model(inputs=inputs, outputs=outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model
