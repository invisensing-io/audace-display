# Changelog

## 0.11.0

Requires `invisensing >= 1.9.0` (publish it to PyPI first). Released with
`audace-display-gui` 0.11.0 (publish it first: the `gui` extra pins it).

- **HDF5 files compressed with inviCodec**, Invisensing's own compression for
  DAS recordings: `INVICODEC_RAW` (raw samples, lossless) and
  `INVICODEC_PHASE` (phase rounded to a multiple of 2^-13 rad) open in every
  view like any other file, with nothing to install or to set: invisensing
  1.9.0 brings the HDF5 filter.
- **`info` and the desktop viewer name the compression**, as for zstd:
  `Compression : INVICODEC_RAW`, or `INVICODEC_PHASE (phase on a 1.221e-04 rad
  grid, error <= 6.104e-05 rad)`.

## 0.10.0

Requires `invisensing >= 1.7.0` (publish it to PyPI first). Released with
`audace-display-gui` 0.10.0 (no change to the viewer; publish it first: the
`gui` extra pins it).

- **Every metre at the file's speed of light in the fibre.** The Audace
  acquisition now takes the fibre's group index `n` (default 1.4682, SMF-28
  at 1550 nm) and writes `v = round(c / n)` m/s into every file; invisensing
  1.7.0 reads it, and the distance axes, the spatial step,
  `--start-distance` / `--end-distance`, `--position` and the gauge length
  follow it (0.408 m per position at 250 MS/s at 1.4682). A recording made
  before the field reads at 2e8 m/s, exactly as with 0.9.1.
- **`info` prints the index**: `Fiber index : 1.4682 (204,190,477 m/s)`;
  `... (200,000,000 m/s; legacy: the file states none)` on an older
  recording; `...; relabelled, the file says 1.49896229)` with the option
  below.
- **`--fiber-group-index N`** on every view (`auto`, `info`, `heatmap`,
  `bandheatmaps`, `fft`, `trace`, `scope`, `inspect`, `demod`): opens the
  file with invisensing's `File(path, fiber_group_index=N)`, which labels the
  recording at that index -- only the labels change, never the samples.
  Any number from 1 to 100; anything else is refused with invisensing's
  sentence (`ERROR: --fiber-group-index: fibre group index ... refused: it
  must be a number from 1 to 100`), exit code 1. Command line only: the
  desktop viewer does not offer it yet (`HIDDEN_OPTIONS`).
- **Demod plugins** receive `meta["light_speed_in_fiber_m_s"]` (int, m/s)
  and `meta["fiber_group_index"]` (float), the speed and index the file's
  metres are at (`docs/DEMOD_PLUGIN.md`).
- The viewer's file summary carries `light_speed_in_fiber_m_s` and
  `fiber_group_index` (additive keys, protocol 1 unchanged).

## 0.9.1

Released with `audace-display-gui` 0.9.1 (publish that one first: the `gui`
extra pins it). Still requires `invisensing >= 1.6.0`.

- **`audace-display gui [FILE] [options]`: the desktop viewer.** It finds the
  viewer's executable (`$AUDACE_DISPLAY_GUI`, the scripts directory of this
  Python's environment, then `PATH`) and starts it with the current
  interpreter (`--python`, unless one is given), so the window's worker is
  this audace-display. The options after `gui` are the viewer's own, passed as
  they are; `--help` is printed by the CLI (the viewer has no console on
  Windows). Without the viewer: one `ERROR:` line saying to run `pip install
  "audace-display[gui]"`, exit code 1.
- **Extra `gui`**: `pip install "audace-display[gui]"` installs
  `audace-display-gui==0.9.1`, the viewer in platform wheels (Linux x86_64 and
  aarch64, Windows x64, macOS arm64), a separate package built from `gui/` by
  `.github/workflows/publish-gui.yml` on a `gui-v*` tag. This package stays
  pure Python. The viewer's changes: `gui/CHANGELOG.md` (the newest line of a
  waterfall at the top, as here).
- Tests pin the orientation of the waterfalls: the newest line at the top,
  time increasing upwards, in the matplotlib heatmap and band panels and the
  pyqtgraph heatmap (unchanged).

## 0.9.0

Requires `invisensing >= 1.6.0` (publish it to PyPI first).

- **`--nanostrain`: a phase shown as strain, in nm/m.** On every view but
  `demod` (auto, `info`, `heatmap`, `bandheatmaps`, `fft`, `trace`, `scope`,
  `inspect`), the file is opened with invisensing's
  `phase_unit="nanostrain"`: `phase / gauge_length_m x
  NANOSTRAIN_PER_RAD_METRE`, with the gauge length the file records
  and invisensing's constant (110.37 nm/m per rad/m). Audace writes the
  gauge length into a phase file only from the release that adds it:
  `--nanostrain` and `--strain-rate` need a recording made with that
  release or a later one. The labels read `strain (nm/m)`, `Var[strain]
  (nm/m)^2` / `log10 Var[strain] (nm/m)^2` with `--variance`,
  `RMS[strain] (nm/m)` per band, `strain (dB, ref=... nm/m)` with `--db`,
  `Amplitude (nm/m)` for a spectrum, in matplotlib and in the pyqtgraph
  view alike. Strain is not an angle: `viridis` and the 1/99 percentiles,
  not the angular scale.
- **Refused** with an `ERROR:` line and exit code 1, no traceback: a file
  that holds no phase, and a phase that does not record its gauge length.
- `info` prints the gauge length of a phase that records one (`Gauge length :
  9.6 m`), and with `--nanostrain` the factor applied and the compression
  bounds in nm/m beside the radians.
- A variance label squares a compound unit whole (`(nm/m)^2`); a simple one
  is unchanged (`rad^2`).
- **`--strain-rate`: a phase shown as strain rate, in nm/m/s** (exclusive
  with `--nanostrain`, same views). The file is opened with invisensing's
  `phase_unit="strain_rate"`: the strain increment from the previous line
  times the real trigger frequency, `(phase[n] - phase[n-1]) /
  gauge_length_m x 110.37 x f_trig`, computed at the full line rate and only
  then decimated. Labels `strain rate (nm/m/s)`, `Var[strain rate]
  (nm/m/s)^2`, `RMS[strain rate] (nm/m/s)`, `Amplitude (nm/m/s)`. `info`
  prints the factor and the time-axis gaps; refused like `--nanostrain`, and
  for a file without a trigger frequency.
- **NaN samples are missing ones.** A strain rate has none on the file's
  first line and after a gap of the time axis (NaN). With `--strain-rate`
  the time bins reduce each cell over its other samples (a cell of NaN only
  stays NaN), and the FFT and band filters take a missing sample as the
  column's mean. In every mode the color limits, the dB reference and the
  log-variance floor come from the finite values, the trace and oscilloscope
  envelopes skip NaN, `inspect` fits its trend to the finite samples, and
  `info` leaves NaN out of its statistics and says how many; data without
  NaN is shown exactly as before.
- **A desktop viewer for Windows and Linux** (`gui/`, a Rust crate built on
  its own, not part of the Python package). It opens a file, offers every
  CLI option of each view (info, heatmap, bandheatmaps, fft, trace, scope,
  inspect) at the CLI's defaults, the channel and the unit (rad, strain,
  strain rate), and draws the result; zooming a waterfall or a trace
  recomputes the decimated window on screen. See `gui/README.md`.
- **`python -m audace_display.gui_worker`**, the viewer's backend: the CLI's
  own views (its parser, its file opening, its `do_<view>`) served over a
  line-delimited JSON protocol with length-framed float arrays, what the CLI
  would hand to matplotlib, byte for byte. The CLI is unchanged.
- **The viewer in French** beside English: chosen in Settings (saved), with
  `--lang en|fr` for one run, the system's locale by default; it switches at
  once. Every text of the window is translated, the CLI's titles, labels,
  `info` text, refusals and warnings included, numbers with a decimal comma.
- **Message codes from the worker**: an error, a warning and the reason a
  view or unit is unavailable carry a stable `code` and its `params` beside
  the English text (`gui_worker.message_codes()` lists them), for the viewer
  to render in its language. Optional fields of protocol 1; the CLI's output
  is unchanged.

## 0.8.0

Requires `invisensing >= 1.5.0` (publish it to PyPI first).

- **The software arctan's recordings open as what they are** (Audace data
  format v1, content-type registry revision 4, read by invisensing 1.5.0).
  The Audace demodulation can now compute the arctan and magnitude in
  software, from the card's raw samples, for every method that used to read
  the card's: AMPLITUDE_ARCTAN, DUI_ARCTAN, DUI_STATEFUL_ARCTAN, besides
  PHASE_SAC. Their files open on their own view, with their unit:
  - 29 `dui_arctan_phase` and 30 `dui_stateful_arctan_phase`: phase, in
    radians (under 0.7.0 / invisensing 1.4.0 they were unknown values read
    from their flags, with a warning);
  - 11 `sw_amplitude_sac`, the software front end's magnitude, now also a
    recording of its own (the AMPLITUDE_ARCTAN output): amplitude, in
    front-end counts — not the card's magnitude, so not convertible to volts;
  - a DUI_ARCTAN / DUI_STATEFUL_ARCTAN recording that keeps the amplitude is
    two files, `phase/` (29 or 30) and `amplitude/` (11), as for the other
    methods.
- No change to the views themselves: every description comes from
  invisensing, so this release only raises the requirement.

## 0.7.0

Requires `invisensing >= 1.4.0` (publish it to PyPI first).

- **Distances are 3.3 % shorter on every file without a spatial step**
  (every file written before data format v1). invisensing 1.4.0 measures
  the fibre with the acquisition's 2·10⁸ m/s instead of 206 856 796 m/s
  (`File.distance` × 0.96685), so `info`'s fibre length and spatial step,
  the distance axes of every view and the columns `--start-distance` /
  `--end-distance` select follow: 487 positions at 100 MS/s span 487.0 m
  instead of 503.7 m. A file of data format v1 carries its own spatial step,
  already on 2·10⁸ m/s.
- **Corrected absolute times.** The Audace acquisition corrects the drift of
  the card's oscillator and the shots it lost (the card's *time map*); the
  recorder writes each HDF5 file's time axis into its attributes and
  invisensing 1.4.0 reads it (`File.line_time_ns`). The absolute times
  `audace-display` shows come from it (new `audace_display.absolute_time_ns`):
  `info` prints the first and last pulse times and how the times were stamped,
  e.g. `cardclock-v1: corrected, +0.098 ms vs the count (tracking, +/-61 us)`.
- Unchanged on purpose: every rate (`line_rate_hz`: `fs` of the spectra and
  band filters, Nyquist, relative time axes, `scope` speed) stays the
  programmed cadence -- the correction moves time labels, not samples. Files
  without a time map show what 0.6.0 showed, plus the last pulse time in `info`.
- **The content type is the reference** (Audace data format v1). What a file
  holds -- its mode, default channel and default view -- comes from its content
  type, which a v1 file needs since it writes no FLOAT / UNSIGNED / INTERLEAVED
  flag. A recording now holds one quantity per file (`phase/` + `amplitude/`,
  `arctan/` + `magnitude/`, `i_component/` + `q_component/`), and each opens on
  its own: phase -> `phase`, amplitude -> `magnitude` (the card's in volts, a
  software front end's as stored), arctan -> `arctan` (rad), I / Q -> `i` / `q`
  (V), a script's output -> `samples`, all as heatmaps; raw stays the
  oscilloscope. The paired files written before (IQ, arctan/magnitude,
  phase/amplitude) read as before. The `amplitude/` and `magnitude/` files used
  to be classified raw (shown as ADC volts, opened in the oscilloscope).
- `info` prints the file's content type (`Content type : dui_coherent_phase`;
  `sw_mozart (Mozart)`), its quantity and unit, the data format version, the
  code of the card that recorded it (`Card : p21` -- `p18`, `p21`, `s125`,
  `s500`), the other half of a split pair, the duration the writer recorded,
  the line period, and the HDF5 compression (`ZSTD_LOSSY_1E4` with its grid
  and error bound). It no longer names a pipeline from the flags (the SCHUBERT
  flag is deprecated). A legacy capture (content type 0) prints no content type
  line and keeps its flag description and pipeline name; the rest of its
  output changes as described here: fibre length and spatial step 3.3 %
  shorter, the last pulse time and, on a file with a binary time anchor, times
  with their UTC offset, the card code when its header carries a card tag
  written before v1, and the statistics of a single column flagged UNSIGNED
  computed on unsigned values.
- Console archive exports (zone variances, `viz_variance` and its Log scale
  `viz_logvar`): channels `variance` and `log_variance`, and `info` names the
  column the variance was computed from. `--variance log` stays a display
  scale (log10 floored below the maximum), not the console's
  `log10(1 + variance)`.
- `.h5` (the HDF5 name of data format v1) and `.hdf5` are both read.
- Demod plugin contract: new `meta` keys `content_type`, `content_type_name`,
  `dtype`, `card`, `spatial_step_m`, `temporal_step_s`. Existing plugins work
  unchanged.
- The `magnitude/` child of a split arctan/magnitude recording shows its real
  values: invisensing 1.4.0 reads it as `uint16` (values above 32767 were shown
  negative).
- `info` prints absolute times with their UTC offset
  (`2026-09-23 14:03:12.123456789+02:00`).
- `inspect --script` probes the plugin's output width on a throwaway instance:
  the instance that streams sees contiguous, in-order chunks from the start of
  the window, as the plugin contract promises (it used to see line 0 first).
- FFT frequency axes are `float64` (they were rounded to `float32`).
- Python 3.13 and 3.14 in the classifiers and in CI; a CI job runs the Qt
  (`interactive`) tests offscreen.

## 0.6.0

Requires `invisensing >= 1.3.0` (publish it to PyPI first).

- **Actual trigger frequency.** A card fires on an integer divider of its clock,
  so a requested frequency that does not divide it is not met exactly (on a
  250 MHz clock: 75,000 Hz requested -> 75,007.5008 Hz). Every line <-> time conversion now
  uses the actual pulse rate (`File.trig_frequency_real_hz`, new
  `audace_display.line_rate_hz`): time axes, `--start-time` / `--duration`,
  `fs` of `fft` / `inspect` / `bandheatmaps`, Nyquist, `scope` playback speed and
  `t =` label. Exact frequencies, files without the attributes and older
  `invisensing` releases give the same outputs as 0.5.2.
- `info` shows the actual frequency next to the requested one when they differ:
  `75,000 Hz (actual 75,007.5008 Hz, +100.0 ppm)`.
- Demod plugin contract: new `trig_frequency_real_hz` key in `meta` and keyword
  (passed only to a plugin that declares it). `trig_frequency` is unchanged
  (the requested integer). Existing plugins work unchanged.
- `info` shows the trigger delay (m) and names the demodulation pipeline
  (Mozart / Schubert) only when the file is demodulated.

## 0.5.2

- `inspect`: time axis anchored at `--start-time`, selected window shown;
  readable acquisition timestamp in `info`.

Earlier versions: see the git history (`git log v0.5.2`).
