"""Reproducible E1 development and validation data. Held-out generation is disabled."""
from dataclasses import dataclass
import numpy as np

KINDS = ("separated", "clustered", "almost_collinear", "exact_collinear",
         "wide_energy", "unequal_sensitivity", "out_of_domain")


@dataclass(frozen=True)
class Example:
    category: str
    event: tuple


def generate(config, split):
    if split not in ("development", "validation"):
        raise ValueError("E1 only opens development and validation")
    seed = config["seeds"][split]
    examples = []
    for n in config["multiplicities"]:
        for category, name in enumerate(KINDS):
            rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, n, category])))
            azimuth = np.linspace(0, 2*np.pi, n, endpoint=False) + rng.uniform(-0.012, 0.012, n)
            scale = rng.uniform(0.8, 1.3, n)
            xy = np.column_stack((np.sin(azimuth), np.cos(azimuth))) * scale[:, None]
            logq = rng.uniform(-2, 3, n)
            if name == "clustered":
                xy = np.array([0.2, -0.3]) + xy * .035
            elif name == "almost_collinear":
                xy[1] = xy[0] + np.array([1e-8, -2e-8])
            elif name == "exact_collinear":
                xy[1] = xy[0]
            elif name == "wide_energy":
                logq = rng.uniform(-16, 16, n)
            elif name == "unequal_sensitivity":
                xy[:, 0] = xy[:, 0] * 1.7
                xy[:, 1] = xy[:, 1] * .006
                xy[1] = xy[0] + np.array([.008, -.002])
            elif name == "out_of_domain":
                xy[0, 0] = 4.5
            event = tuple(tuple(map(float, row)) for row in np.column_stack((np.exp(logq), xy)))
            examples.append(Example(name, event))
    return examples
