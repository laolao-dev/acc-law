"""Deterministic benign utility-function padding generator for Gate 1b (condition P).

Appends readable, normally named, unreferenced general-purpose utility functions to the end
of an L0 program without touching original logic, without comments/decoys, and matching L1
byte size within +-5% (targeting +-1.5%).
"""

from __future__ import annotations

import random

GATE1B_PROGRAMS: tuple[str, ...] = ("a_k3", "a_k12", "b_k3", "b_k12", "c_k3", "c_k12")
PADDING_SEED = 20261129


def _render_utility_block(idx: int, rng: random.Random) -> str:
    """Render one clean, readable, uncalled utility function from a fixed 8-template library."""
    template_id = idx % 8
    suffix = f"{idx:03d}"

    if template_id == 0:
        ms_hour = 3_600_000
        ms_min = 60_000
        default_pad = rng.choice((2, 3))
        return f"""
function formatDurationMillis_{suffix}(totalMillis, includeSubseconds = false) {{
  const clamped = Math.max(0, Math.floor(Number(totalMillis) || 0));
  const days = Math.floor(clamped / {24 * ms_hour});
  const hours = Math.floor((clamped % {24 * ms_hour}) / {ms_hour});
  const minutes = Math.floor((clamped % {ms_hour}) / {ms_min});
  const seconds = Math.floor((clamped % {ms_min}) / 1000);
  const millis = clamped % 1000;
  const parts = [];
  if (days > 0) {{
    parts.push(String(days) + "d");
  }}
  if (hours > 0 || parts.length > 0) {{
    parts.push(String(hours).padStart({default_pad}, "0") + "h");
  }}
  parts.push(String(minutes).padStart(2, "0") + "m");
  parts.push(String(seconds).padStart(2, "0") + "s");
  if (includeSubseconds) {{
    parts.push(String(millis).padStart(3, "0") + "ms");
  }}
  return parts.join(" ");
}}
"""

    if template_id == 1:
        def_win = rng.choice((3, 5, 7, 10))
        return f"""
function computeWindowSummary_{suffix}(seriesValues, windowSpan = {def_win}) {{
  if (!Array.isArray(seriesValues) || seriesValues.length === 0) {{
    return [];
  }}
  const span = Math.max(1, Math.floor(windowSpan));
  const summaries = [];
  for (let endIdx = 0; endIdx < seriesValues.length; endIdx += 1) {{
    const startIdx = Math.max(0, endIdx - span + 1);
    let sum = 0;
    let minVal = Infinity;
    let maxVal = -Infinity;
    let count = 0;
    for (let cursor = startIdx; cursor <= endIdx; cursor += 1) {{
      const val = Number(seriesValues[cursor]) || 0;
      sum += val;
      if (val < minVal) minVal = val;
      if (val > maxVal) maxVal = val;
      count += 1;
    }}
    const mean = sum / count;
    let sqDiff = 0;
    for (let cursor = startIdx; cursor <= endIdx; cursor += 1) {{
      const diff = (Number(seriesValues[cursor]) || 0) - mean;
      sqDiff += diff * diff;
    }}
    summaries.push({{ mean, minVal, maxVal, variance: sqDiff / count }});
  }}
  return summaries;
}}
"""

    if template_id == 2:
        scale = rng.choice((100, 1000))
        return f"""
function convertRgbToHsl_{suffix}(redChannel, greenChannel, blueChannel) {{
  const r = Math.min(255, Math.max(0, Number(redChannel) || 0)) / 255;
  const g = Math.min(255, Math.max(0, Number(greenChannel) || 0)) / 255;
  const b = Math.min(255, Math.max(0, Number(blueChannel) || 0)) / 255;
  const maxCh = Math.max(r, g, b);
  const minCh = Math.min(r, g, b);
  const delta = maxCh - minCh;
  let hue = 0;
  const lightness = (maxCh + minCh) / 2;
  let saturation = 0;
  if (delta !== 0) {{
    saturation = delta / (1 - Math.abs(2 * lightness - 1));
    if (maxCh === r) {{
      hue = 60 * (((g - b) / delta) % 6);
    }} else if (maxCh === g) {{
      hue = 60 * ((b - r) / delta + 2);
    }} else {{
      hue = 60 * ((r - g) / delta + 4);
    }}
  }}
  if (hue < 0) {{
    hue += 360;
  }}
  return {{
    hue: Math.round(hue * {scale}) / {scale},
    saturation: Math.round(saturation * {scale}) / {scale},
    lightness: Math.round(lightness * {scale}) / {scale},
  }};
}}
"""

    if template_id == 3:
        page_sz = rng.choice((10, 20, 25, 50))
        return f"""
function paginateCollection_{suffix}(records, requestedPage = 1, pageSize = {page_sz}) {{
  const source = Array.isArray(records) ? records : [];
  const perPage = Math.max(1, Math.floor(Number(pageSize) || {page_sz}));
  const totalItems = source.length;
  const totalPages = Math.max(1, Math.ceil(totalItems / perPage));
  const currentPage = Math.min(totalPages, Math.max(1, Math.floor(Number(requestedPage) || 1)));
  const startOffset = (currentPage - 1) * perPage;
  const endOffset = Math.min(totalItems, startOffset + perPage);
  return {{
    items: source.slice(startOffset, endOffset),
    currentPage,
    perPage,
    totalItems,
    totalPages,
    hasPreviousPage: currentPage > 1,
    hasNextPage: currentPage < totalPages,
  }};
}}
"""

    if template_id == 4:
        bins_default = rng.choice((5, 8, 10, 12))
        return f"""
function buildNumericHistogram_{suffix}(observations, bucketCount = {bins_default}) {{
  if (!Array.isArray(observations) || observations.length === 0) {{
    return [];
  }}
  const numBuckets = Math.max(1, Math.floor(bucketCount));
  let low = Number(observations[0]) || 0;
  let high = low;
  for (let i = 1; i < observations.length; i += 1) {{
    const v = Number(observations[i]) || 0;
    if (v < low) low = v;
    if (v > high) high = v;
  }}
  const span = high === low ? 1 : high - low;
  const width = span / numBuckets;
  const buckets = [];
  for (let b = 0; b < numBuckets; b += 1) {{
    buckets.push({{
      binIndex: b,
      lowerBound: low + b * width,
      upperBound: low + (b + 1) * width,
      frequency: 0,
    }});
  }}
  for (let i = 0; i < observations.length; i += 1) {{
    const v = Number(observations[i]) || 0;
    const rawIdx = Math.floor((v - low) / width);
    const idx = Math.min(numBuckets - 1, Math.max(0, rawIdx));
    buckets[idx].frequency += 1;
  }}
  return buckets;
}}
"""

    if template_id == 5:
        steps_def = rng.choice((4, 8, 16))
        return f"""
function samplePolylineSegment_{suffix}(xStart, yStart, xEnd, yEnd, stepCount = {steps_def}) {{
  const totalSteps = Math.max(1, Math.floor(Number(stepCount) || {steps_def}));
  const sx = Number(xStart) || 0;
  const sy = Number(yStart) || 0;
  const ex = Number(xEnd) || 0;
  const ey = Number(yEnd) || 0;
  const coordinates = [];
  for (let step = 0; step <= totalSteps; step += 1) {{
    const ratio = step / totalSteps;
    const px = sx + (ex - sx) * ratio;
    const py = sy + (ey - sy) * ratio;
    const distFromOrigin = Math.hypot(px, py);
    coordinates.push({{ step, px, py, distFromOrigin }});
  }}
  return coordinates;
}}
"""

    if template_id == 6:
        return f"""
function transposeMatrixGrid_{suffix}(matrixRows) {{
  if (!Array.isArray(matrixRows) || matrixRows.length === 0) {{
    return [];
  }}
  const rowCount = matrixRows.length;
  const colCount = Array.isArray(matrixRows[0]) ? matrixRows[0].length : 0;
  const result = [];
  for (let col = 0; col < colCount; col += 1) {{
    const nextRow = [];
    for (let row = 0; row < rowCount; row += 1) {{
      const sourceRow = matrixRows[row];
      nextRow.push(Array.isArray(sourceRow) && col < sourceRow.length ? sourceRow[col] : null);
    }}
    result.push(nextRow);
  }}
  return result;
}}
"""

    periods_def = rng.choice((6, 12, 24))
    return f"""
function buildAmortizationRows_{suffix}(principalAmount, periodicRate, totalPeriods = {periods_def}) {{
  const periods = Math.max(1, Math.floor(Number(totalPeriods) || {periods_def}));
  let balance = Math.max(0, Number(principalAmount) || 0);
  const rate = Math.max(0, Number(periodicRate) || 0);
  const schedule = [];
  const payment =
    rate === 0
      ? balance / periods
      : (balance * rate) / (1 - Math.pow(1 + rate, -periods));
  for (let period = 1; period <= periods; period += 1) {{
    const interestPart = balance * rate;
    const principalPart = Math.min(balance, payment - interestPart);
    balance = Math.max(0, balance - principalPart);
    schedule.push({{
      period,
      paymentAmount: payment,
      interestPart,
      principalPart,
      endingBalance: balance,
    }});
  }}
  return schedule;
}}
"""


def generate_padded_program_js(
    l0_source: str,
    target_bytes: int,
    prog_id: str,
    *,
    max_rel_diff: float = 0.05,
    base_seed: int = PADDING_SEED,
) -> str:
    """Append benign uncalled utility functions after verbatim l0_source until byte length is
    within +-max_rel_diff of target_bytes.
    """
    if not l0_source.endswith("\n"):
        l0_source = l0_source + "\n"

    prog_offset = sum((i + 1) * b for i, b in enumerate(prog_id.encode("ascii")))
    rng = random.Random(base_seed + prog_offset)

    order_pool = list(range(1, 500))
    rng.shuffle(order_pool)

    chunks: list[str] = [l0_source]
    cur_bytes = len(l0_source.encode("utf-8"))
    idx_cursor = 0

    while cur_bytes < target_bytes * (1.0 - max_rel_diff * 0.5):
        block_id = order_pool[idx_cursor % len(order_pool)] + idx_cursor * 500
        idx_cursor += 1
        block = _render_utility_block(block_id, rng)
        block_bytes = len(block.encode("utf-8"))
        # If adding this block would overshoot target_bytes * (1 + max_rel_diff), stop if already within tolerance
        if (
            cur_bytes + block_bytes > target_bytes * (1.0 + max_rel_diff)
            and abs(cur_bytes - target_bytes) / target_bytes <= max_rel_diff
        ):
            break
        chunks.append(block)
        cur_bytes += block_bytes
        if abs(cur_bytes - target_bytes) / target_bytes <= 0.015:
            break

    result = "".join(chunks)
    final_bytes = len(result.encode("utf-8"))
    rel_diff = abs(final_bytes - target_bytes) / target_bytes
    if rel_diff > max_rel_diff:
        raise RuntimeError(
            f"Failed to match target_bytes={target_bytes} within {max_rel_diff:.1%} for {prog_id}: got {final_bytes} ({rel_diff:.2%})"
        )
    return result
