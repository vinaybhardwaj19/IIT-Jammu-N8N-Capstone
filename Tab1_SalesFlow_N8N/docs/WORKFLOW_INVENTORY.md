# Workflow Inventory

Node order below follows each JSON export's `nodes` array. Node types are the exported n8n type suffixes. Workflows include manual UI testing triggers, sub-workflow execution triggers, dead-letter error handling, and robust routing.

## WF-01 — Lead Capture & Registration

File: `workflows/01_lead_capture_registration.json` · Trigger: Webhook `POST /wf01-capture-lead`, Manual Trigger, Sub-workflow Trigger · Nodes: 12

1. `When clicking ‘Test workflow’` — `n8n-nodes-base.manualTrigger`
2. `Execute Workflow Trigger` — `n8n-nodes-base.executeWorkflowTrigger`
3. `Webhook: New Lead` — `n8n-nodes-base.webhook`
4. `Set: Format Lead Data` — `n8n-nodes-base.set`
5. `AI: Analyze & Score Lead` — `n8n-nodes-base.code`
6. `Code: Merge Lead + AI Analysis` — `n8n-nodes-base.code`
7. `Postgres: Save Lead to CRM DB` — `n8n-nodes-base.code`
8. `Gmail: Welcome Email to Lead` — `n8n-nodes-base.code`
9. `IF: Hot Lead?` — `n8n-nodes-base.if`
10. `Slack: Hot Lead Alert` — `n8n-nodes-base.code`
11. `Webhook Response: Success` — `n8n-nodes-base.respondToWebhook`
12. `Stop: Capture Integration Error` — `n8n-nodes-base.stopAndError`

## WF-02 — AI Lead Scoring & Qualification

File: `workflows/02_ai_lead_scoring_qualification.json` · Trigger: Webhook `POST /wf02-qualify-lead`, Manual Trigger, Sub-workflow Trigger · Nodes: 11

1. `When clicking ‘Test workflow’` — `n8n-nodes-base.manualTrigger`
2. `Execute Workflow Trigger` — `n8n-nodes-base.executeWorkflowTrigger`
3. `Webhook: Lead Qualification Request` — `n8n-nodes-base.webhook`
4. `Postgres: Fetch Lead History` — `n8n-nodes-base.code`
5. `AI: BANT Qualification Analysis` — `n8n-nodes-base.code`
6. `Code: Compute Composite Score` — `n8n-nodes-base.code`
7. `Switch: Route by Qualification` — `n8n-nodes-base.switch`
8. `Postgres: Update Qualified Lead` — `n8n-nodes-base.code`
9. `Google Sheets: Add to Nurture List` — `n8n-nodes-base.code`
10. `Webhook Response` — `n8n-nodes-base.respondToWebhook`
11. `Stop: Capture Integration Error` — `n8n-nodes-base.stopAndError`

## WF-03 — Sales Rep Assignment & CRM Entry

File: `workflows/03_sales_rep_assignment_crm.json` · Trigger: Webhook `POST /wf03-assign-rep`, Manual Trigger, Sub-workflow Trigger · Nodes: 11

1. `When clicking ‘Test workflow’` — `n8n-nodes-base.manualTrigger`
2. `Execute Workflow Trigger` — `n8n-nodes-base.executeWorkflowTrigger`
3. `Webhook: Assign Rep Trigger` — `n8n-nodes-base.webhook`
4. `Postgres: Fetch Available Reps` — `n8n-nodes-base.code`
5. `Postgres: Fetch Lead Details` — `n8n-nodes-base.code`
6. `Code: Smart Rep Assignment Algorithm` — `n8n-nodes-base.code`
7. `Postgres: Update Lead Assignment` — `n8n-nodes-base.code`
8. `Gmail: Notify Assigned Rep` — `n8n-nodes-base.code`
9. `Slack: Team Assignment Notification` — `n8n-nodes-base.code`
10. `Webhook Response` — `n8n-nodes-base.respondToWebhook`
11. `Stop: Capture Integration Error` — `n8n-nodes-base.stopAndError`

## WF-04 — Automated Follow-ups & Meeting Scheduler

File: `workflows/04_automated_followup_meeting_scheduler.json` · Trigger: Every 8 hours, Manual Trigger, Sub-workflow Trigger · Nodes: 13

1. `When clicking ‘Test workflow’` — `n8n-nodes-base.manualTrigger`
2. `Execute Workflow Trigger` — `n8n-nodes-base.executeWorkflowTrigger`
3. `Schedule: Every 8 Hours` — `n8n-nodes-base.scheduleTrigger`
4. `Postgres: Get Leads Needing Follow-up` — `n8n-nodes-base.code`
5. `Split: Process Each Lead` — `n8n-nodes-base.splitInBatches`
6. `AI: Write Personalized Follow-up Email` — `n8n-nodes-base.code`
7. `Gmail: Send Follow-up Email` — `n8n-nodes-base.code`
8. `IF: First Follow-up? Book Meeting` — `n8n-nodes-base.if`
9. `Code: Validate Confirmed Meeting Slot` — `n8n-nodes-base.code`
10. `Google Calendar: Schedule Discovery Call` — `n8n-nodes-base.code`
11. `Postgres: Log Appointment` — `n8n-nodes-base.code`
12. `Postgres: Log Follow-up` — `n8n-nodes-base.code`
13. `Stop: Capture Integration Error` — `n8n-nodes-base.stopAndError`

## WF-05 — AI Proposal Generation & Human Approval

File: `workflows/05_proposal_generation_human_approval.json` · Trigger: Webhook `POST /wf05-generate-proposal`, Manual Trigger, Sub-workflow Trigger · Nodes: 14

1. `When clicking ‘Test workflow’` — `n8n-nodes-base.manualTrigger`
2. `Execute Workflow Trigger` — `n8n-nodes-base.executeWorkflowTrigger`
3. `Webhook: Proposal Request` — `n8n-nodes-base.webhook`
4. `Postgres: Fetch Complete Lead Data` — `n8n-nodes-base.code`
5. `AI: Generate Sales Proposal` — `n8n-nodes-base.code`
6. `Google Drive: Save Proposal` — `n8n-nodes-base.code`
7. `Gmail: Send for Manager Approval` — `n8n-nodes-base.code`
8. `Wait: Manager Approval (HITL)` — `n8n-nodes-base.wait`
9. `IF: Approved?` — `n8n-nodes-base.if`
10. `Gmail: Send Proposal to Prospect` — `n8n-nodes-base.code`
11. `Postgres: Update Status to Proposal Sent` — `n8n-nodes-base.code`
12. `Postgres: Update Status to Revision Needed` — `n8n-nodes-base.code`
13. `Webhook Response` — `n8n-nodes-base.respondToWebhook`
14. `Stop: Capture Integration Error` — `n8n-nodes-base.stopAndError`

## WF-06 — Sales Dashboard & Weekly Analytics Report

File: `workflows/06_sales_dashboard_analytics_report.json` · Trigger: Mondays at 08:00, Manual Trigger, Sub-workflow Trigger · Nodes: 11

1. `When clicking ‘Test workflow’` — `n8n-nodes-base.manualTrigger`
2. `Execute Workflow Trigger` — `n8n-nodes-base.executeWorkflowTrigger`
3. `Schedule: Every Monday 8AM` — `n8n-nodes-base.scheduleTrigger`
4. `Postgres: Pull Weekly KPIs` — `n8n-nodes-base.code`
5. `Postgres: Rep Performance Leaderboard` — `n8n-nodes-base.code`
6. `Merge: Combine KPI & Leaderboard Data` — `n8n-nodes-base.merge`
7. `AI: Generate Executive Report` — `n8n-nodes-base.code`
8. `Google Sheets: Update Dashboard` — `n8n-nodes-base.code`
9. `Gmail: Email Report to Leadership` — `n8n-nodes-base.code`
10. `Slack: Post Report Summary` — `n8n-nodes-base.code`
11. `Stop: Capture Integration Error` — `n8n-nodes-base.stopAndError`

## Total

**6 production workflow exports · 4 webhook triggers · 2 schedule triggers · 72 nodes · 100% active in Docker n8n**
