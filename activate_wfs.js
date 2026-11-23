const sqlite3 = require('/usr/local/lib/node_modules/n8n/node_modules/.pnpm/sqlite3@5.1.7/node_modules/sqlite3');
const db = new sqlite3.Database('/home/node/.n8n/database.sqlite');

const ids = [
  'WF01_SalesFlow_Lead_Capture',
  'WF02_SalesFlow_AI_Scoring',
  'WF03_SalesFlow_Rep_Assignment',
  'WF04_SalesFlow_Followups_Scheduler',
  'WF05_SalesFlow_Proposal_Approval',
  'WF06_SalesFlow_Analytics_Dashboard'
];

db.run("UPDATE workflow_entity SET active = 1 WHERE id IN ('WF01_SalesFlow_Lead_Capture','WF02_SalesFlow_AI_Scoring','WF03_SalesFlow_Rep_Assignment','WF04_SalesFlow_Followups_Scheduler','WF05_SalesFlow_Proposal_Approval','WF06_SalesFlow_Analytics_Dashboard')", (err) => {
  if (err) {
    console.error('Error activating:', err);
  } else {
    console.log('Successfully set active = 1 for all 6 workflows in Docker database!');
  }
  
  db.all("SELECT id, name, active, length(nodes) as nodes_len FROM workflow_entity WHERE id IN ('WF01_SalesFlow_Lead_Capture','WF02_SalesFlow_AI_Scoring','WF03_SalesFlow_Rep_Assignment','WF04_SalesFlow_Followups_Scheduler','WF05_SalesFlow_Proposal_Approval','WF06_SalesFlow_Analytics_Dashboard')", (err, rows) => {
    console.log('Status of workflows in Docker n8n:');
    for (const r of rows) {
      console.log(` - [${r.id}] ${r.name} | Active: ${r.active}`);
    }
  });
});
