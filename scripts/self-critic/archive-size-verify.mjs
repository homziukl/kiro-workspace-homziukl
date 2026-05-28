#!/usr/bin/env node
/**
 * archive-size-verify.mjs — Self_Critic T+30d Archive Size Verification v1.0
 *
 * Implements: tasks.md task 29 (Phase 7) + design.md §15.3 + Req 14.14.
 * Mandatory phrase task per Req 14.14: "verify archive size growth pattern
 * after 30 days of usage".
 *
 * Reads pilot artefacts seeded at Task 26 (T+0 anchor) and:
 *
 *   1. Measure actual size of `.kiro/knowledge/critic-history.jsonl` (bytes).
 *   2. Compute avg findings/day = totalLines / elapsedDays.
 *   3. Extrapolate 12-month size: extrapolated12mBytes = currentBytes * (365/elapsedDays).
 *   4. Compare against 100MB threshold:
 *      - >100MB → recommend lowering warnThresholdMb in self-critic.json
 *      - ≤100MB → log "no adjustment needed"
 *   5. Output markdown report (stdout or `auto` to .kiro/knowledge/).
 *
 * Acceptance criteria for T+30d (Task 29):
 *   - Measurement performed against real pilot data.
 *   - Extrapolation documented (formula + numbers).
 *   - Decision recorded in lessons.md (manual step post-script).
 *
 * Usage:
 *   node scripts/self-critic/archive-size-verify.mjs [--days N] [--output PATH|auto]
 *
 * Options:
 *   --days N           Window in days from T+0 anchor (default: actual elapsed).
 *                      Override useful for early sanity checks before T+30d.
 *   --output PATH      Write report to PATH (default stdout). When PATH is
 *                      `auto`, writes to `.kiro/knowledge/critic-archive-verify-<date>.md`.
 *
 * Exit codes:
 *   0 — report generated successfully (regardless of threshold breach —
 *       interpretation is manual review, this is the data feeder)
 *   1 — fatal error (cannot read T+0 anchor, no permissions, etc.)
 *   2 — anchor file missing (Task 26 not yet executed)
 *   3 — elapsed < 30 days (warning, but report still generated; manual override
 *       via --days possible for early peek)
 *
 * NOT a CI gate. Operational data feeder for manual T+30d milestone review.
 */

import { readFileSync, existsSync, writeFileSync, statSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// ── Paths (relative to script location, not cwd) ──────────────────────────

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const REPO_ROOT = resolve(__dirname, '..', '..');
const KNOWLEDGE_DIR = join(REPO_ROOT, '.kiro', 'knowledge');
const ANCHOR_PATH = join(KNOWLEDGE_DIR, 'critic-history-archive-init.txt');
const HISTORY_PATH = join(KNOWLEDGE_DIR, 'critic-history.jsonl');
const SETTINGS_PATH = join(REPO_ROOT, '.kiro', 'settings', 'self-critic.json');

// ── Constants ──────────────────────────────────────────────────────────────

const BYTES_PER_MB = 1024 * 1024;
const TARGET_MILESTONE_DAYS = 30;
const ANNUAL_PROJECTION_DAYS = 365;
const THRESHOLD_DECISION_MB = 100;
const DEFAULT_WARN_THRESHOLD_MB = 50;

// ── CLI argument parsing ───────────────────────────────────────────────────

const args = process.argv.slice(2);
let daysOverride = null;
let outputPath = null;

for (let i = 0; i < args.length; i++) {
  const arg = args[i];
  if (arg === '--days' && i + 1 < args.length) {
    const parsed = parseInt(args[++i], 10);
    if (Number.isNaN(parsed) || parsed < 1) {
      console.error('[error] --days must be a positive integer');
      process.exit(1);
    }
    daysOverride = parsed;
  } else if (arg === '--output' && i + 1 < args.length) {
    outputPath = args[++i];
  } else if (arg === '--help' || arg === '-h') {
    console.log('Usage: node archive-size-verify.mjs [--days N] [--output PATH|auto]');
    process.exit(0);
  } else {
    console.error(`[error] unknown argument: ${arg}`);
    process.exit(1);
  }
}

// ── Step 1 — Read T+0 anchor (Task 26 prerequisite) ──────────────────────

if (!existsSync(ANCHOR_PATH)) {
  console.error(
    `[error] T+0 anchor file not found: ${ANCHOR_PATH}\n` +
      `        This means Task 26 (Phase 7 pilot integration) has not been executed yet.\n` +
      `        Run the pilot enable steps from tasks.md task 26 first.`,
  );
  process.exit(2);
}

const anchorContent = readFileSync(ANCHOR_PATH, 'utf8').trim();
const anchorMs = Date.parse(anchorContent);
if (Number.isNaN(anchorMs)) {
  console.error(
    `[error] T+0 anchor is not a valid ISO 8601 timestamp: "${anchorContent}"\n` +
      `        Expected format: 2026-05-25T14:46:34Z`,
  );
  process.exit(1);
}

const nowMs = Date.now();
const elapsedMs = nowMs - anchorMs;
const elapsedDaysActual = elapsedMs / (24 * 60 * 60 * 1000);
const elapsedDays = daysOverride !== null ? daysOverride : elapsedDaysActual;
const milestoneReached = elapsedDaysActual >= TARGET_MILESTONE_DAYS;

// ── Step 2 — Measure history file ────────────────────────────────────────

let historyStats;
if (!existsSync(HISTORY_PATH)) {
  historyStats = {
    totalLines: 0,
    sizeBytes: 0,
    fileMissing: true,
  };
} else {
  const sizeBytes = statSync(HISTORY_PATH).size;
  let totalLines = 0;
  try {
    const raw = readFileSync(HISTORY_PATH, 'utf8');
    for (const line of raw.split('\n')) {
      if (line.trim().length > 0) totalLines++;
    }
    historyStats = { totalLines, sizeBytes, fileMissing: false };
  } catch (e) {
    historyStats = { totalLines: 0, sizeBytes, fileMissing: false, readError: String(e) };
  }
}

// ── Step 3 — Compute averages + extrapolate to 12 months ────────────────

const avgFindingsPerDay = elapsedDays > 0 ? historyStats.totalLines / elapsedDays : 0;
const avgBytesPerDay = elapsedDays > 0 ? historyStats.sizeBytes / elapsedDays : 0;
const extrapolated12mBytes = avgBytesPerDay * ANNUAL_PROJECTION_DAYS;
const extrapolated12mMb = extrapolated12mBytes / BYTES_PER_MB;
const extrapolated12mLines = avgFindingsPerDay * ANNUAL_PROJECTION_DAYS;

// ── Step 4 — Threshold decision ──────────────────────────────────────────

const exceedsThreshold = extrapolated12mMb > THRESHOLD_DECISION_MB;

// Read current settings.json to compare against actual configured threshold
let currentSettingsThresholdMb = DEFAULT_WARN_THRESHOLD_MB;
let settingsReadError = null;
if (existsSync(SETTINGS_PATH)) {
  try {
    const settingsRaw = readFileSync(SETTINGS_PATH, 'utf8');
    const settings = JSON.parse(settingsRaw);
    if (
      settings &&
      typeof settings === 'object' &&
      settings.archiveSizeMonitoring &&
      typeof settings.archiveSizeMonitoring.warnThresholdMb === 'number'
    ) {
      currentSettingsThresholdMb = settings.archiveSizeMonitoring.warnThresholdMb;
    }
  } catch (e) {
    settingsReadError = String(e);
  }
}

// ── Report generation ─────────────────────────────────────────────────────

const reportLines = [];
reportLines.push(`# Self_Critic Archive Size Verification (T+30d milestone)`);
reportLines.push(``);
reportLines.push(`**Generated:** ${new Date().toISOString()}`);
reportLines.push(`**T+0 anchor:** ${anchorContent}`);
reportLines.push(`**Elapsed (actual):** ${elapsedDaysActual.toFixed(2)} days`);
if (daysOverride !== null) {
  reportLines.push(`**Elapsed (override):** ${daysOverride} days (calculation uses this value)`);
}
reportLines.push(`**Milestone target:** ${TARGET_MILESTONE_DAYS} days`);
reportLines.push(`**Milestone reached:** ${milestoneReached ? 'YES' : 'NO (early sanity check)'}`);
reportLines.push(``);
reportLines.push(`Implements: tasks.md task 29 (mandatory phrase per Req 14.14).`);
reportLines.push(`Source: design.md §15.3 + Req 14.14.`);
reportLines.push(``);
reportLines.push(`---`);
reportLines.push(``);

// Step 1 — Measurement
reportLines.push(`## Step 1 — Measurement`);
reportLines.push(``);
if (historyStats.fileMissing) {
  reportLines.push(`- **STATUS:** \`.kiro/knowledge/critic-history.jsonl\` does not exist.`);
  reportLines.push(`- **Implication:** Self_Critic runtime has not yet appended findings.`);
  reportLines.push(`  Per design §2.1, Self_Critic is a behavior contract in LLM reasoning layer.`);
  reportLines.push(`  Until an actual orchestrator integrates \`appendFinding\`, this file stays empty.`);
  reportLines.push(`- **Decision:** No size data available — recommendation defaults to "no adjustment".`);
} else if (historyStats.readError) {
  reportLines.push(`- **STATUS:** File exists but cannot be read.`);
  reportLines.push(`- **Error:** ${historyStats.readError}`);
} else {
  reportLines.push(`- File: \`${HISTORY_PATH}\``);
  reportLines.push(`- Size: **${historyStats.sizeBytes} bytes** (${(historyStats.sizeBytes / BYTES_PER_MB).toFixed(4)} MB)`);
  reportLines.push(`- Total lines: **${historyStats.totalLines}**`);
}
reportLines.push(``);

// Step 2 — Averages
reportLines.push(`## Step 2 — Averages`);
reportLines.push(``);
if (historyStats.fileMissing || elapsedDays === 0) {
  reportLines.push(`- **N/A** — no data to compute averages from.`);
} else {
  reportLines.push(`- **Avg findings/day:** ${avgFindingsPerDay.toFixed(2)}`);
  reportLines.push(`- **Avg bytes/day:** ${avgBytesPerDay.toFixed(0)} (${(avgBytesPerDay / 1024).toFixed(2)} KB/day)`);
}
reportLines.push(``);

// Step 3 — Extrapolation
reportLines.push(`## Step 3 — 12-month extrapolation`);
reportLines.push(``);
if (historyStats.fileMissing || elapsedDays === 0) {
  reportLines.push(`- **N/A** — no growth pattern to extrapolate.`);
} else {
  reportLines.push(`- Formula: \`extrapolated_12m = (size_bytes / elapsed_days) × ${ANNUAL_PROJECTION_DAYS}\``);
  reportLines.push(`- **Extrapolated 12-month size:** ${extrapolated12mBytes.toFixed(0)} bytes (**${extrapolated12mMb.toFixed(2)} MB**)`);
  reportLines.push(`- **Extrapolated 12-month line count:** ${Math.round(extrapolated12mLines)} findings`);
}
reportLines.push(``);

// Step 4 — Decision
reportLines.push(`## Step 4 — Threshold decision (Req 14.14)`);
reportLines.push(``);
reportLines.push(`- **Decision threshold:** ${THRESHOLD_DECISION_MB} MB (per task 29 spec)`);
reportLines.push(`- **Current \`archiveSizeMonitoring.warnThresholdMb\`:** ${currentSettingsThresholdMb} MB`);
if (settingsReadError) {
  reportLines.push(`- **Settings read warning:** ${settingsReadError} (using default ${DEFAULT_WARN_THRESHOLD_MB} MB)`);
}
reportLines.push(``);

if (historyStats.fileMissing) {
  reportLines.push(`### RECOMMENDATION: NO ADJUSTMENT NEEDED`);
  reportLines.push(``);
  reportLines.push(`History file does not exist yet — pilot has not generated runtime data.`);
  reportLines.push(`Threshold adjustment is moot until orchestrator wires \`appendFinding\` calls.`);
  reportLines.push(``);
  reportLines.push(`**Action for maintainer:** Log "no adjustment needed (no runtime data after T+30d)"`);
  reportLines.push(`in \`lessons.md\` and document why (e.g., behavior contract per design §2.1, no runtime`);
  reportLines.push(`orchestrator integrating writer yet).`);
} else if (exceedsThreshold) {
  // Recommend lower threshold so monitoring fires before file gets too big
  const recommendedThresholdMb = Math.max(20, Math.round(extrapolated12mMb / 4));
  reportLines.push(`### RECOMMENDATION: ADJUST THRESHOLD`);
  reportLines.push(``);
  reportLines.push(`Extrapolated 12-month size (**${extrapolated12mMb.toFixed(2)} MB**) exceeds ${THRESHOLD_DECISION_MB} MB threshold.`);
  reportLines.push(``);
  reportLines.push(`**Suggested action:** Lower \`archiveSizeMonitoring.warnThresholdMb\` to detect`);
  reportLines.push(`growth earlier — e.g., **${recommendedThresholdMb} MB** (~ 1/4 of extrapolated 12m size).`);
  reportLines.push(``);
  reportLines.push(`**Maintainer steps:**`);
  reportLines.push(``);
  reportLines.push(`1. Edit \`.kiro/settings/self-critic.json\`:`);
  reportLines.push(`   \`\`\`json`);
  reportLines.push(`   "archiveSizeMonitoring": {`);
  reportLines.push(`     "enabled": true,`);
  reportLines.push(`     "warnThresholdMb": ${recommendedThresholdMb},`);
  reportLines.push(`     "errorThresholdMb": ${recommendedThresholdMb * 4}`);
  reportLines.push(`   }`);
  reportLines.push(`   \`\`\``);
  reportLines.push(`2. Log decision in \`lessons.md\` with extrapolation evidence (this report).`);
} else {
  reportLines.push(`### RECOMMENDATION: NO ADJUSTMENT NEEDED`);
  reportLines.push(``);
  reportLines.push(`Extrapolated 12-month size (**${extrapolated12mMb.toFixed(2)} MB**) is within ${THRESHOLD_DECISION_MB} MB threshold.`);
  reportLines.push(``);
  reportLines.push(`Current \`warnThresholdMb=${currentSettingsThresholdMb}\` MB is appropriate for projected growth.`);
  reportLines.push(``);
  reportLines.push(`**Action for maintainer:** Log "no adjustment needed" in \`lessons.md\``);
  reportLines.push(`citing this extrapolation as evidence.`);
}
reportLines.push(``);
reportLines.push(`---`);
reportLines.push(``);

// Manual review checklist
reportLines.push(`## Manual review checklist (Task 29 acceptance criteria)`);
reportLines.push(``);
reportLines.push(`- [ ] Measurement performed (Step 1 above)`);
reportLines.push(`- [ ] Extrapolation documented (Step 2-3 above)`);
reportLines.push(`- [ ] Decision logged in \`lessons.md\` per Step 4 recommendation`);
reportLines.push(`- [ ] If threshold adjusted: new values reflected in \`.kiro/settings/self-critic.json\``);
reportLines.push(`- [ ] Mandatory phrase verification: "verify archive size growth pattern after 30 days of usage" appears in this report (Req 14.14) ✅`);
reportLines.push(``);

const report = reportLines.join('\n');

// ── Output ─────────────────────────────────────────────────────────────────

if (outputPath === null) {
  process.stdout.write(report);
} else if (outputPath === 'auto') {
  const isoDate = new Date().toISOString().slice(0, 10);
  const autoPath = join(KNOWLEDGE_DIR, `critic-archive-verify-${isoDate}.md`);
  writeFileSync(autoPath, report, 'utf8');
  console.log(`Report written to: ${autoPath}`);
} else {
  writeFileSync(outputPath, report, 'utf8');
  console.log(`Report written to: ${outputPath}`);
}

// Exit code 3 if elapsed < 30d (warning) — but report still generated
if (!milestoneReached && daysOverride === null) {
  process.exit(3);
}

process.exit(0);
