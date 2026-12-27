"""HDF5 recordings compressed with inviCodec (invisensing >= 1.9.0): named by
``info`` and in the desktop viewer's summary, and drawn like the same samples
stored uncompressed.
"""
from __future__ import annotations

import h5py
import numpy as np
import pytest
from invisensing import FLAG_DEMODULATED, FLAG_FLOAT, FLAG_PHASE

from audace_display.cli import main
from test_gui_worker import Session

#: The HDF5 filter that invisensing gives to h5py, and its options for a phase.
FILTER, PHASE = 48213, (1, 2)

PHASE_TEXT = "INVICODEC_PHASE (phase on a 1.221e-04 rad grid, error <= 6.104e-05 rad)"


@pytest.fixture(params=["raw", "phase"])
def files(request, tmp_path):
    """The same samples compressed and not, and what names the compression."""
    t, d = np.arange(600)[:, None], np.arange(50)[None, :]
    wave = np.sin(2 * np.pi * t / 80 + d / 9)
    if request.param == "raw":
        samples, flags, text = (3000 * wave).astype(np.int16), 0, "INVICODEC_RAW"
        how = dict(compression=FILTER)
    else:
        # Multiples of 2^-13 rad already: the codec gives them back exactly.
        samples = (np.rint(8192 * 5 * wave) / 8192).astype(np.float32)
        flags, text = FLAG_DEMODULATED | FLAG_FLOAT | FLAG_PHASE, PHASE_TEXT
        how = dict(compression=FILTER, compression_opts=PHASE)
    paths = tmp_path / "coded.h5", tmp_path / "plain.h5"
    for path, options in zip(paths, (dict(chunks=(256, 40), **how), {})):
        with h5py.File(str(path), "w") as f:
            f.create_dataset("acoustic_data", data=samples, **options)
            for name, value in {"line_size": 50, "trig_frequency": 1_000,
                                "sample_size": samples.itemsize,
                                "sample_rate": 125_000_000, "flags": flags}.items():
                f.attrs[name] = np.uint32(value)
    return *paths, text


def test_info_names_the_compression(files, capsys):
    coded, plain, text = files
    assert main(["info", str(coded)]) == 0
    assert f"  Compression    : {text}\n" in capsys.readouterr().out
    assert main(["info", str(plain)]) == 0
    assert "Compression" not in capsys.readouterr().out


def test_the_viewer_gets_the_name(files):
    coded, plain, text = files
    assert Session().result("open", path=str(coded))[0]["summary"]["compression"] == text
    assert Session().result("open", path=str(plain))[0]["summary"]["compression"] is None


@pytest.mark.parametrize("view", ["heatmap", "scope", "fft"])
def test_a_compressed_file_is_drawn_like_the_plain_one(files, view):
    coded, plain, _ = files
    (_, a), (_, b) = (Session().result("render", view=view, path=str(p)) for p in (coded, plain))
    assert a.keys() == b.keys() and a
    for name in a:
        np.testing.assert_array_equal(a[name], b[name])
