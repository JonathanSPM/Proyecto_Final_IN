
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler


def features(t):
    h = t.hour + t.minute / 60
    d = t.weekday()

    return [
        np.sin(h * 2 * np.pi / 24),
        np.cos(h * 2 * np.pi / 24),
        np.sin(d * 2 * np.pi / 7),
        np.cos(d * 2 * np.pi / 7)
    ]


def predict(samples, target, k=3):

    if len(samples) < max(24, k):
        return None

    if len({s[2] for s in samples}) < 2:
        return None

    X = np.array([
        features(s[0]) for s in samples
    ])

    y = [s[2] for s in samples]

    cut = int(len(y) * 0.8)

    accuracy = None

    if cut >= k:

        scale = StandardScaler().fit(X[:cut])

        model = KNeighborsClassifier(
            n_neighbors=k
        )

        model.fit(
            scale.transform(X[:cut]),
            y[:cut]
        )

        accuracy = model.score(
            scale.transform(X[cut:]),
            y[cut:]
        )

    scale = StandardScaler().fit(X)

    model = KNeighborsClassifier(
        n_neighbors=k
    )

    model.fit(
        scale.transform(X),
        y
    )

    q = scale.transform([
        features(target)
    ])

    indexes = model.kneighbors(
        q,
        return_distance=False
    )[0]

    return (
        model.predict(q)[0],
        accuracy,
        [samples[i] for i in indexes]
    )
