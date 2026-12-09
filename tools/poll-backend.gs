/**
 * Live polls for the FAE Taounate website (free, runs on the union's Google account).
 * Setup: Google Sheet → Extensions → Apps Script → paste this file → Deploy → New deployment
 *        → Web app, Execute as: Me, Who has access: Anyone → copy the /exec URL into POLL_API in index.html.
 * Every vote is one row in the "votes" sheet (time, poll, option, device). One vote per device per poll.
 * To reset a poll, delete its rows. To read results, just look at the sheet.
 */
const SHEET = 'votes';

function doGet(e) {
  const p = e.parameter || {};
  const poll = 'p_' + String(p.poll || '').replace(/[^\w-]/g, '').slice(0, 40);
  const n = Math.max(1, Math.min(parseInt(p.n, 10) || 10, 20));
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName(SHEET) || ss.insertSheet(SHEET);
  if (sh.getLastRow() === 0) sh.appendRow(['time', 'poll', 'option', 'device']);
  let mine = -1;

  const read = () => sh.getLastRow() > 1 ? sh.getRange(2, 2, sh.getLastRow() - 1, 3).getValues() : [];
  const dev = String(p.dev || '').replace(/[^\w-]/g, '').slice(0, 64);

  if (p.vote !== undefined && dev) {
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      const prev = read().find(r => r[0] === poll && r[2] === dev);
      const opt = parseInt(p.vote, 10);
      if (prev) mine = Number(prev[1]);
      else if (opt >= 0 && opt < n) { sh.appendRow([new Date(), poll, opt, dev]); mine = opt; }
    } finally { lock.releaseLock(); }
  }

  const rows = read();
  const counts = new Array(n).fill(0);
  rows.forEach(r => { const o = Number(r[1]); if (r[0] === poll && o >= 0 && o < n) counts[o]++; });
  if (mine < 0 && dev) { const m = rows.find(r => r[0] === poll && r[2] === dev); if (m) mine = Number(m[1]); }
  const out = { counts: counts, total: counts.reduce((a, b) => a + b, 0), mine: mine };
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}
