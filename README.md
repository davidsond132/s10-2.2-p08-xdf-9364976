# 1998 Chevy S10 2.2L LN2 P08 TunerPro XDF — OSID 9364976

A TunerPro definition file (XDF) for the **GM P08 PCM** in a
**1998 Chevrolet S10 2.2L (LN2 pushrod four-cylinder), manual transmission**:

| | |
|---|---|
| PCM | GM P08, service no. **16228016**, hardware 16204850 |
| Operating system | **OSID 9364976** |
| Calibration | 9365043, broadcast code CPJS |
| XDF format | TunerPro XDFFORMAT 1.70, 31 parameters |

## The project, short version

- **Truck:** 1998 Chevy S10, 2.2L LN2, manual transmission, GM P08 PCM,
  OSID 9364976.
- **Goal:** turbocharge it at a safe 4–6 psi on stock everything — no
  intercooler — guarded by a wideband AFR gauge, premium fuel, and a
  hard lift at 12.0 AFR or leaner under boost.
- **Problem:** no TunerPro XDF existed for any P08 operating system, so
  the stock tune couldn't be edited with free tools.
- **What was done:** stock PCM read with PCM Hammer + OBDX Pro VX; fuel,
  spark, and PE tables located by tracing the OS lookup code in the bin;
  segment checksum solved; every XDF address byte-verified against the
  stock file.
- **Status:** XDF done (31 parameters). Next step is idle logging to
  prove MAP-row kPa and spark scaling. Nothing has been flashed yet.
- **Safety:** log first, wideband before boost, start at 4 psi. Use at
  your own risk.

![XDF parameter categories](images/parameter-categories.png)
![Fuel tables in the XDF](images/fuel-tables.png)

No ready-made XDF for any P08 operating system could be found anywhere
(forums, GitHub, TunerPro definitions, Universal Patcher) as of
December 2026, so this one was built by reverse-engineering a verified
stock PCM read: tracing the actual table-lookup code in the OS, then
byte-checking every XDF address against the stock bin.

![Main VE table opened with this XDF](images/main-ve-table.png)

## ⚠️ Read this before using it

- **Your OSID must match.** This XDF is mapped against OSID **9364976**
  specifically. The same P08 PCM and 2.2L LN2 engine were also used in the
  Chevrolet Cavalier, Pontiac Sunfire, GMC Sonoma, and Isuzu Hombre of the
  same era, but those vehicles run **different operating systems and
  calibrations** — table addresses may differ. If your OSID is not
  9364976, do not assume these addresses are correct for your bin.
  Verify every table against your own stock read before editing.
- **Values are raw bytes where scaling is unproven.** No kPa-per-row or
  spark-degree conversion has been invented. Hypotheses are written in
  each table's description and are **not** applied: VE% ≈ raw/2,
  spark degrees ≈ (raw−57)/4, PE byte is equivalence-like with
  128 = neutral. Treat these as unproven until logging confirms them.
  MAP rows are labeled `MAProw0–13` (row 0 = lowest MAP) precisely
  because kPa per row is not yet proven.
- **`Candidate_DoNotEdit` means do not edit.** That category holds PE
  enable gates and a fuel scalar/multiplier whose identity is not proven.
  They are included for reference and future identification only.
- **Transmission and emissions tables are intentionally omitted** (the
  source truck is a manual). This is a fuel/spark-focused definition.
- This is a community reverse-engineering project, not a commercial
  product. **Use at your own risk** — a bad flash can brick a PCM, and a
  bad tune can damage an engine.

## What's in it

31 parameters in five categories:

### Fuel
- **Main_VE_A / Main_VE_B_duplicate** — main volumetric-efficiency
  (fuel) table, 14 MAP rows × 17 RPM columns (600–3800 RPM). Two
  byte-identical copies exist in the calibration; **edit both the same**
  until logging proves which one is active.
- **HighRPM_VE** — fuel table above ~3800 RPM, 10 MAP rows ×
  3800–7000 RPM.
- **Idle_LowLoad_VE** — fuel table used at low load / idle.
- **MAP_Correction_1D** — MAP correction curve.

### Spark
- **Main_Spark_A_Low / High (+ duplicates)** — main ignition timing,
  17 load rows × 13 RPM columns. Low = base timing, High = high-octane;
  the PCM blends between them based on knock learn. Edit both copies.
- **Spark_B_Low / High (+ duplicates)** — a second timing family indexed
  by temperature (exact operating mode unproven).
- **Idle spark** 1D table.

### PE_AFR (medium confidence)
- **PE_AFR_A / B / C** — power-enrichment desired-AFR tables vs throttle
  position, plus a neutral (all-128) reference table. Axis breakpoints
  are code-traced; the value scaling is a hypothesis only.

### Scalars
MAP sensor gain/offset, TPS cap/filter, idle-VE threshold, spark offset,
and similar code-traced constants. Don't change MAP/TPS scalars without
logging first.

### Candidate_DoNotEdit
PE TPS/RPM gates and a fuel scalar + multiplier table (possibly
injector-related, **unproven**). Reference only.

## Confidence levels

- **Code-traced (high):** VE tables, main spark A/B identity and axes,
  MAP/TPS scalars, and the checksum algorithm. Verified by tracing the
  OS lookup routines and byte-checking every XDF address/dimension
  against the stock bin; the XDF loads with 31 parameters and the
  Main VE grid matches stock bytes exactly.
- **Medium:** PE/AFR tables and axis, Spark B operating-mode role,
  idle spark.
- **Candidate / not yet found:** PE enable gates, injector flow/offset,
  rev/speed limiter, and fan temperatures are **not** credibly
  identified yet and are either in `Candidate_DoNotEdit` or absent.

## How to use

1. Read your PCM (e.g. PCM Hammer + an OBDX Pro) and confirm
   **OSID 9364976**. Keep that stock read untouched, backed up in two
   places.
2. Make a **copy** of the stock bin with a new name (e.g.
   `s10-tune-v1.bin`). Never edit your only stock backup.
3. In TunerPro: **File → Open Bin** → pick the copy, then
   **XDF → Select XDF** → pick `S10-2.2-P08-9364976.xdf`.
4. Edit the copy and save it.
5. **Fix the checksum** — this XDF does not correct checksums inside
   TunerPro. Use the included helper:

   ```
   python3 s10_checksum.py fix <your-copy.bin>
   python3 s10_checksum.py verify <your-copy.bin>
   ```

   `verify` must report `[OK]` before you flash anything.
   (Algorithm: bytesum of `[0x0–0x3FFF] + [0x8010–0x7FFFB] & 0xFFFF`,
   stored big-endian at `0x8004`. This reproduces the stock checksum
   word exactly. The transmission calibration segment is covered by the
   same sum; there is no separate trans checksum.)
6. Write with PCM Hammer only with the battery charged / on a tender,
   laptop plugged in, accessories off, and your stock bin ready to
   restore if anything goes wrong.

## Safety: verify before you boost

This definition was built to support a low-boost turbo conversion, and
the same cautions apply to anyone using it:

- **Log first.** Before flashing any edit, log idle and cruise
  (RPM, MAP, TPS, spark advance, knock retard) and compare against the
  table cells to prove MAP-row kPa, spark-degree scaling, and which
  VE/spark duplicate is active.
- **Wideband before boost.** Do not run boost on the stock narrowband
  sensor alone. Sanity-check the wideband near 14.7 AFR at warm
  idle/cruise first.
- **Start low:** ~4 psi first, premium fuel, lift immediately at
  12.0 AFR or leaner under boost, pull roughly 1° of timing per psi in
  the high-MAP rows. The stock 1-bar MAP sensor cannot see boost, so
  the top MAP rows carry boost fueling — which rows those are in kPa is
  exactly what logging must pin down first. A 2-bar MAP sensor is
  **not** plug-and-play on this OS; MAP scaling is not yet fully
  identified.

## What's missing / wanted

- Rev limiter and speed limiter locations
- Fan on/off temperatures
- Injector flow rate and offset identification
- MAP row kPa values (from logging) and confirmed VE/spark/PE scaling
- Which VE/spark duplicate is active, and Spark B's operating mode
- Confirmation (or corrections) from other OSID 9364976 owners, and
  table-layout comparisons from other P08 OSIDs (Cavalier/Sunfire/Sonoma)

## Contributions

Issues and pull requests welcome — especially datalogs that pin down
axis scaling, identification of the missing scalars, or corrections
backed by code tracing or a second stock read. If you verify a table
on a different P08 OSID, please say which OSID and how you verified it.

## License

MIT — see [LICENSE](LICENSE). The XDF, checksum helper, and docs are
free to use, copy, and improve; keeping the warnings above with any
redistribution is appreciated.
