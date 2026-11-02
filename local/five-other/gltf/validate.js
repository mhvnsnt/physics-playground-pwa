const fs = require('fs');
const { validateBytes } = require('gltf-validator');
(async () => {
  const file = process.argv[2];
  const data = new Uint8Array(fs.readFileSync(file));
  const report = await validateBytes(data);
  console.log(JSON.stringify({ file, issues: report.issues, info: report.info }, null, 2).slice(0, 4000));
  fs.writeFileSync(file + '.report.json', JSON.stringify(report, null, 2));
  console.log('REPORT_WRITTEN', file + '.report.json');
})();
