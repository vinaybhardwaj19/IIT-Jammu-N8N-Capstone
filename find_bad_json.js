const sqlite3 = require('/usr/local/lib/node_modules/n8n/node_modules/.pnpm/sqlite3@5.1.7/node_modules/sqlite3');
const db = new sqlite3.Database('/home/node/.n8n/database.sqlite');

db.all("SELECT name FROM sqlite_master WHERE type='table'", (err, tables) => {
  if (err) { console.error(err); return; }
  let completed = 0;
  for (const t of tables) {
    const tbl = t.name;
    db.all(`SELECT * FROM "${tbl}"`, (err, rows) => {
      if (rows) {
        for (const r of rows) {
          for (const [k, v] of Object.entries(r)) {
            if (typeof v === 'string' && (v.startsWith('{') || v.startsWith('['))) {
              try {
                JSON.parse(v);
              } catch (e) {
                console.error(`🚨 BAD JSON in table "${tbl}", col "${k}": ${e.message}`);
                console.error('Snippet around 3289:', v.substring(3270, 3320));
              }
            }
          }
        }
      }
      completed++;
      if (completed === tables.length) {
        console.log('Finished scanning all tables.');
      }
    });
  }
});
