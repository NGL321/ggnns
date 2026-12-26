"""Weight matrices of trained networks: some come inside Python packages, and one is trained here.

The packages are only read, not run. Put them somewhere with
`pip download --no-deps silero-vad==6.3 magika==1.0.3`, unpack them into one folder, and set TRAINED to it.
"""

import json
import os
import struct
from pathlib import Path

import numpy as np

FOLDER = Path(os.environ.get("TRAINED", "/tmp/w/site"))


def flat(weights):
    """One row for every neuron that hears."""
    return np.asarray(weights, float).reshape(len(weights), -1)


def _safetensors(path):
    raw = path.read_bytes()
    length = struct.unpack("<Q", raw[:8])[0]
    result = {}
    for name, one in json.loads(raw[8 : 8 + length]).items():
        if name != "__metadata__" and one["dtype"] == "F32":
            start, end = one["data_offsets"]
            result[name] = np.frombuffer(raw[8 + length + start : 8 + length + end], np.float32).reshape(one["shape"])
    return result


def _onnx(path):
    import onnx
    from onnx import numpy_helper

    return {one.name: numpy_helper.to_array(one) for one in onnx.load(str(path)).graph.initializer}


def speech_detector():
    """Silero VAD: four layers of convolutions and an LSTM of 128 neurons that says if somebody speaks."""
    found = _safetensors(FOLDER / "silero_vad/data/silero_vad_16k.safetensors")
    result = {f"speech, convolution {number}": flat(found[f"conv{number}.weight"]) for number in (1, 2, 3, 4)}
    for number, gate in enumerate(("input gate", "forget gate", "content", "output gate")):
        result[f"speech, LSTM to itself, {gate}"] = found["lstm_cell.weight_hh"][
            128 * number : 128 * (number + 1)
        ].astype(float)
    result["speech, LSTM from below, content"] = found["lstm_cell.weight_ih"][256:384].astype(float)
    return result


def file_types():
    """Magika: says what type a file has from its bytes."""
    found = _onnx(FOLDER / "magika/models/standard_v3_3/model.onnx")
    large = {name: one for name, one in found.items() if one.size > 5000}
    names = {
        (257, 64): "file types, bytes",
        (512, 256, 5, 1): "file types, convolution",
        (512, 214): "file types, answer",
    }
    return {names[one.shape]: flat(one) for one in large.values() if one.shape in names}


def digits():
    """A network with two layers of 64 neurons, trained here on 1,797 small pictures of digits."""
    from sklearn.datasets import load_digits
    from sklearn.neural_network import MLPClassifier

    pictures, answers = load_digits(return_X_y=True)
    network = MLPClassifier((64, 64), max_iter=400, random_state=0, alpha=1e-3).fit(pictures / 16, answers)
    first, second, _ = (weights.T for weights in network.coefs_)
    return {"digits, from the picture": first, "digits, second layer": second}


def everything():
    return {**digits(), **speech_detector(), **file_types()}
