"""Patch an exported Amaro script without changing its spreadsheet, menu or credential.
The input/output must stay private: the existing project contains a legacy secret.
"""
from pathlib import Path
import sys

def patch(source):
    source = source.replace("'amaro_insights_v2'", "'amaro_insights_v3'")
    source = source.replace('const INSIGHTS_CACHE_SECONDS = 21600;', 'const INSIGHTS_CACHE_SECONDS = 300;')
    source = source.replace("version: 'amaro-analytics-v1'", "version: 'amaro-analytics-v2-durable'")
    source = source.replace('function appendEvent(payload) {', '''function appendEvent(payload) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try { return appendEventLocked(payload); } finally { lock.releaseLock(); }
}

function appendEventLocked(payload) {''')
    source = source.replace('id: `event_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`,', "id: String(payload.id || Utilities.getUuid()),")
    source = source.replace('created_at: payload.timestamp || now,', 'created_at: payload.timestamp || payload.created_at || now,')
    source = source.replace("  sheet.appendRow(headers.map((header) => event[header] || ''));", '''  const idColumn = headers.indexOf('id') + 1;
  if (idColumn && sheet.getLastRow() > 1) {
    const match = sheet.getRange(2, idColumn, sheet.getLastRow() - 1, 1)
      .createTextFinder(event.id).matchEntireCell(true).useRegularExpression(false).findNext();
    if (match) return { id: event.id, duplicate: true };
  }
  sheet.appendRow(headers.map((header) => event[header] ?? ''));''')
    source = source.replace('if (sheetPayload) {', "if (sheetPayload && Date.now() - Date.parse(sheetPayload.collected_at || 0) < INSIGHTS_CACHE_SECONDS * 1000) {")
    source = source.replace('const rows = readObjects(sheet).map(normalizeStoredEvent);', '''const rawRows = readObjects(sheet).map(normalizeStoredEvent);
  // Old copies remain untouched. Count logical events once, including legacy replay markers.
  const rows = [...new Map(rawRows.map((event, index) => {
    const marker = String(event.source_detail || '').match(/qrstack_event_id=([^ |]+)/);
    return [marker ? marker[1] : event.id || `legacy-row-${index}`, event];
  })).values()];''')
    source = source.replace('daily_accesses: dailyCounts(periodPageViews),', 'daily_accesses: dailyCounts(periodPageViews),\n    daily_events: dailyCounts(periodRows),')
    return source

if __name__ == '__main__':
    before = Path(sys.argv[1]).read_text(encoding='utf-8')
    assert 'function appendEvent(payload)' in before and 'function getLunchRows()' in before
    Path(sys.argv[2]).write_text(patch(before), encoding='utf-8')
