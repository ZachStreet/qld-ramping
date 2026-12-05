// Scrape monthly Patient Off-Stretcher Time (POST) and lost minutes per ambulance
// for Queensland's 26 largest EDs from the Queensland Health "Our Performance" site.
//
// There is no open-data download for POST. The site draws it with embedded Power BI
// reports, and Power BI's JavaScript API can export each chart's data (the same as
// "Export data" in a chart's menu). This script uses that export.
//
// How to run:
//   1. Open any hospital's emergency care page, e.g.
//      https://www.performance.health.qld.gov.au/view-performance-by-facility/hospitals/princess-alexandra/emergency-care
//   2. Scroll down so the Power BI report loads.
//   3. Paste this script into the browser console. It takes about 6 minutes and
//      downloads post_by_hospital_monthly.csv when done.
//
// Output columns: metric, area, year, month, value
//   pct30   = % of Code 1 and 2 patients moved off the stretcher within 30 minutes
//   n30     = number of patients moved off the stretcher within 30 minutes
//   lostmin = average lost minutes per ambulance (minutes beyond the 30-minute target)
//
// Last run: 5 Dec 2026. Covered Jan 2023 to Sep 2026 (the report's year slicer starts at 2023).

(async () => {
  const M = window['powerbi-client'].models;
  const report = window.powerbi.embeds[0];
  const sleep = ms => new Promise(r => setTimeout(r, ms));

  // Area_Name values as the report spells them. The Mater is filtered by Area_Key instead.
  const names = ['Bundaberg', 'Caboolture', 'Cairns', 'Gladstone', 'Gold Coast University', 'Gympie',
    'Hervey Bay', 'Ipswich', 'Logan', 'Mackay', 'Maryborough', 'Mount Isa', 'Nambour', 'Prince Charles',
    'Princess Alexandra', 'Queen Elizabeth II', "Queensland Children's", 'Redcliffe', 'Redland', 'Robina',
    'Rockhampton', "Royal Brisbane & Women's", 'Sunshine Coast University', 'Toowoomba', 'Townsville'];
  const facilities = names.map(n => ({ name: n, col: 'Area_Name', val: n }))
    .concat([{ name: 'Mater', col: 'Area_Key', val: '00001' }]);
  const years = [2023, 2024, 2025, 2026];

  // Report pages holding the monthly data tables.
  const pages = { post: '89dd6a61d31c7c3a0854', lost: '678cee8072a298043c11' };
  const labels = {
    'Percentage of patients transferred off stretcher within 30 minutes': 'pct30',
    'Number of patients transferred off stretcher in less than 30 minutes': 'n30',
    'Lost minutes per ambulance': 'lostmin',
  };

  const basic = (target, values) => ({ $schema: 'http://powerbi.com/product/schema#basic', target, filterType: 1, operator: 'In', values });
  const parseCsv = text => text.split(/\r?\n/).slice(1).filter(l => l.trim()).map(line => {
    const cells = []; let cur = '', quoted = false;
    for (const ch of line) {
      if (ch === '"') quoted = !quoted;
      else if (ch === ',' && !quoted) { cells.push(cur); cur = ''; }
      else cur += ch;
    }
    cells.push(cur);
    return cells;
  });

  const rows = [];
  for (const pageId of Object.values(pages)) {
    await report.setPage(pageId); await sleep(3000);
    const visuals = await (await report.getActivePage()).getVisuals();
    const table = visuals.find(v => v.type === 'pivotTable');
    let yearSlicer = null;
    for (const s of visuals.filter(v => v.type === 'slicer')) {
      const state = await s.getSlicerState();
      if (/year/i.test(state.targets[0].column)) yearSlicer = { slicer: s, target: state.targets[0] };
    }
    for (const f of facilities) {
      await report.updateFilters(M.FiltersOperations.ReplaceAll,
        [basic({ table: 'trauma_and_illness', column: f.col }, [f.val])]);
      for (const y of years) {
        await yearSlicer.slicer.setSlicerState({ filters: [basic(yearSlicer.target, [y])] });
        await sleep(1300);
        const csv = (await table.exportData(M.ExportDataType.Summarized)).data;
        for (const [label, month, value] of parseCsv(csv)) {
          rows.push([labels[label] || label, f.name, y, month.trim(), value.replace(/[,%]/g, '')]);
        }
      }
      console.log('done', f.name);
    }
  }

  const out = ['metric,area,year,month,value']
    .concat(rows.map(r => r.map(x => /[,"]/.test(x) ? '"' + String(x).replace(/"/g, '""') + '"' : x).join(',')))
    .join('\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([out], { type: 'text/csv' }));
  a.download = 'post_by_hospital_monthly.csv';
  a.click();
  console.log('rows', rows.length);
})();
