import sys

# 1. Update Tab2_SalesAI_Agents/src/tools/revops_engine.py
revops_path = 'Tab2_SalesAI_Agents/src/tools/revops_engine.py'
with open(revops_path, 'r', encoding='utf-8') as f:
    rev_text = f.read()

rev_text = rev_text.replace('\r\n', '\n')

# Replace the dark card in calculate_deterministic_roi
old_rev_card = '''    html_card = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0f172a; border-radius: 14px; padding: 22px; color: white; border: 1px solid #1e293b;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 14px; margin-bottom: 18px;">
            <div>
                <h3 style="margin: 0; color: #38bdf8; font-size: 18px; font-weight: 800;">⚡ Algorithmic RevOps Revenue Model</h3>
                <p style="margin: 3px 0 0; color: #94a3b8; font-size: 12px;">Deterministic mathematical forecast derived from lead response velocity curves</p>
            </div>
            <span style="background: #38bdf820; color: #38bdf8; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 8px;">100% Deterministic (Non-AI)</span>
        </div>

        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-bottom: 18px;">
            <div style="background: #1e293b; padding: 14px; border-radius: 10px; border-left: 4px solid #38bdf8;">
                <div style="font-size: 11px; color: #94a3b8; text-transform: uppercase;">Conversion Lift Multiplier</div>
                <div style="font-size: 26px; font-weight: 800; color: white; margin-top: 4px;">+{velocity_lift:.2f}x</div>
                <div style="font-size: 11px; color: #38bdf8; margin-top: 2px;">{baseline_conv_rate*100:.1f}% → {automated_conv_rate*100:.1f}% win rate</div>
            </div>

            <div style="background: #1e293b; padding: 14px; border-radius: 10px; border-left: 4px solid #34d399;">
                <div style="font-size: 11px; color: #94a3b8; text-transform: uppercase;">Incremental Annual Revenue</div>
                <div style="font-size: 26px; font-weight: 800; color: #34d399; margin-top: 4px;">+${incremental_revenue_yr:,.0f}</div>
                <div style="font-size: 11px; color: #94a3b8; margin-top: 2px;">+{incremental_deals_yr:.1f} extra deals closed/yr</div>
            </div>

            <div style="background: #1e293b; padding: 14px; border-radius: 10px; border-left: 4px solid #f59e0b;">
                <div style="font-size: 11px; color: #94a3b8; text-transform: uppercase;">Rep Productivity Saved</div>
                <div style="font-size: 26px; font-weight: 800; color: #f59e0b; margin-top: 4px;">{hours_saved_monthly:,.0f} hrs/mo</div>
                <div style="font-size: 11px; color: #94a3b8; margin-top: 2px;">${labor_cost_savings_yr:,.0f}/yr in SDR capacity</div>
            </div>

            <div style="background: #1e293b; padding: 14px; border-radius: 10px; border-left: 4px solid #a855f7;">
                <div style="font-size: 11px; color: #94a3b8; text-transform: uppercase;">Projected 3-Year ROI</div>
                <div style="font-size: 26px; font-weight: 800; color: #c084fc; margin-top: 4px;">{three_year_roi_pct:,.0f}%</div>
                <div style="font-size: 11px; color: #34d399; margin-top: 2px;">Payback period: ~18 days</div>
            </div>
        </div>

        <div style="background: #182234; border-radius: 8px; padding: 12px; font-size: 11px; color: #94a3b8; line-height: 1.5;">
            <strong style="color: white;">Formula Verification:</strong> Lead response velocity model $R_{{lift}} = \\min(3.85, 1 + 0.55 \\cdot \\log_{{10}}(T_{{manual}} / T_{{auto}}))$. Evaluated across {monthly_inbound:,} monthly inquiries with an automated response baseline of 90 seconds.
        </div>
    </div>
    """'''

new_rev_card = '''    html_card = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #ffffff; border-radius: 14px; padding: 22px; color: #0f172a; border: 1px solid #cbd5e1; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #e2e8f0; padding-bottom: 14px; margin-bottom: 18px;">
            <div>
                <h3 style="margin: 0; color: #1e40af; font-size: 18px; font-weight: 800;">⚡ Algorithmic RevOps Revenue Model</h3>
                <p style="margin: 3px 0 0; color: #64748b; font-size: 12px;">Deterministic mathematical forecast derived from lead response velocity curves</p>
            </div>
            <span style="background: #eff6ff; color: #2563eb; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 8px; border: 1px solid #bfdbfe;">100% Deterministic (Non-AI)</span>
        </div>

        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-bottom: 18px;">
            <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 14px; border-radius: 10px; border-left: 4px solid #2563eb;">
                <div style="font-size: 11px; color: #64748b; font-weight: 700; text-transform: uppercase;">Conversion Lift Multiplier</div>
                <div style="font-size: 26px; font-weight: 800; color: #0f172a; margin-top: 4px;">+{velocity_lift:.2f}x</div>
                <div style="font-size: 11px; color: #2563eb; margin-top: 2px; font-weight: 600;">{baseline_conv_rate*100:.1f}% → {automated_conv_rate*100:.1f}% win rate</div>
            </div>

            <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 14px; border-radius: 10px; border-left: 4px solid #10b981;">
                <div style="font-size: 11px; color: #64748b; font-weight: 700; text-transform: uppercase;">Incremental Annual Revenue</div>
                <div style="font-size: 26px; font-weight: 800; color: #059669; margin-top: 4px;">+${incremental_revenue_yr:,.0f}</div>
                <div style="font-size: 11px; color: #64748b; margin-top: 2px;">+{incremental_deals_yr:.1f} extra deals closed/yr</div>
            </div>

            <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 14px; border-radius: 10px; border-left: 4px solid #f59e0b;">
                <div style="font-size: 11px; color: #64748b; font-weight: 700; text-transform: uppercase;">Rep Productivity Saved</div>
                <div style="font-size: 26px; font-weight: 800; color: #d97706; margin-top: 4px;">{hours_saved_monthly:,.0f} hrs/mo</div>
                <div style="font-size: 11px; color: #64748b; margin-top: 2px;">${labor_cost_savings_yr:,.0f}/yr in SDR capacity</div>
            </div>

            <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 14px; border-radius: 10px; border-left: 4px solid #8b5cf6;">
                <div style="font-size: 11px; color: #64748b; font-weight: 700; text-transform: uppercase;">Projected 3-Year ROI</div>
                <div style="font-size: 26px; font-weight: 800; color: #7c3aed; margin-top: 4px;">{three_year_roi_pct:,.0f}%</div>
                <div style="font-size: 11px; color: #059669; margin-top: 2px; font-weight: 600;">Payback period: ~18 days</div>
            </div>
        </div>

        <div style="background: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px; font-size: 11px; color: #475569; line-height: 1.5;">
            <strong style="color: #0f172a;">Formula Verification:</strong> Lead response velocity model $R_{{lift}} = \\min(3.85, 1 + 0.55 \\cdot \\log_{{10}}(T_{{manual}} / T_{{auto}}))$. Evaluated across {monthly_inbound:,} monthly inquiries with an automated response baseline of 90 seconds.
        </div>
    </div>
    """'''

start = rev_text.find('html_card = f"""')
assert start != -1, "start of html_card not found"
end = rev_text.find('return {', start)
assert end != -1, "end of html_card not found"

rev_text = rev_text[:start] + new_rev_card + "\n\n    " + rev_text[end:]

# Replace dark header in risk matrix
old_risk_tr = '<tr style="background: #0f172a; color: white;">'
new_risk_tr = '<tr style="background: #f1f5f9; color: #334155; border-bottom: 2px solid #cbd5e1;">'
assert old_risk_tr in rev_text, "old_risk_tr not found"
rev_text = rev_text.replace(old_risk_tr, new_risk_tr, 1)

with open(revops_path, 'w', encoding='utf-8') as f:
    f.write(rev_text)
print("revops_engine.py converted to crisp light theme!")

# 2. Update render_battlecard_display in gradio_app.py
with open('gradio_app.py', 'r', encoding='utf-8') as f:
    app_text = f.read()

app_text = app_text.replace('\r\n', '\n')

old_battlecard = '''    return f"""
    <div style="background:#1e293b;border:1px solid #334155;border-radius:12px;padding:24px;margin-top:12px;color:#f8fafc;font-family:system-ui,-apple-system,sans-serif;">
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #334155;padding-bottom:12px;margin-bottom:16px;">
        <h3 style="margin:0;font-size:20px;color:#38bdf8;">⚔️ Competitive Intelligence: {card['competitor']}</h3>
        <span style="background:#0284c7;color:#fff;font-size:12px;padding:4px 10px;border-radius:20px;font-weight:600;">ENTERPRISE ALTERNATIVE</span>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px;">
        <div style="background:#0f172a;padding:14px;border-radius:8px;border-left:4px solid #ef4444;">
          <div style="font-size:12px;color:#94a3b8;font-weight:600;text-transform:uppercase;margin-bottom:4px;">Competitor Vulnerability</div>
          <div style="font-size:14px;line-height:1.5;color:#fca5a5;">{card['primary_weakness']}</div>
        </div>
        <div style="background:#0f172a;padding:14px;border-radius:8px;border-left:4px solid #10b981;">
          <div style="font-size:12px;color:#94a3b8;font-weight:600;text-transform:uppercase;margin-bottom:4px;">SalesFlow AI Advantage</div>
          <div style="font-size:14px;line-height:1.5;color:#6ee7b7;">{card['salesflow_advantage']}</div>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;">
        <div style="background:#0f172a;padding:12px;border-radius:8px;border-top:3px solid #38bdf8;">
          <div style="font-size:11px;color:#94a3b8;font-weight:600;">MIGRATION SPEED</div>
          <div style="font-size:13px;color:#e2e8f0;margin-top:4px;">{card['migration_timeline']}</div>
        </div>
        <div style="background:#0f172a;padding:12px;border-radius:8px;border-top:3px solid #a855f7;">
          <div style="font-size:11px;color:#94a3b8;font-weight:600;">COST COMPARISON</div>
          <div style="font-size:13px;color:#e2e8f0;margin-top:4px;">{card['cost_comparison']}</div>
        </div>
        <div style="background:#0f172a;padding:12px;border-radius:8px;border-top:3px solid #f59e0b;">
          <div style="font-size:11px;color:#94a3b8;font-weight:600;">KILLER CAPABILITY</div>
          <div style="font-size:13px;color:#e2e8f0;margin-top:4px;">{card['killer_feature']}</div>
        </div>
      </div>
    </div>
    """'''

new_battlecard = '''    return f"""
    <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 12px; padding: 24px; margin-top: 12px; color: #0f172a; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); font-family: system-ui, -apple-system, sans-serif;">
      <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #e2e8f0; padding-bottom: 12px; margin-bottom: 16px;">
        <h3 style="margin: 0; font-size: 20px; color: #1e40af;">⚔️ Competitive Intelligence: {card['competitor']}</h3>
        <span style="background: #eff6ff; color: #2563eb; font-size: 12px; padding: 4px 12px; border-radius: 20px; font-weight: 700; border: 1px solid #bfdbfe;">ENTERPRISE ALTERNATIVE</span>
      </div>
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px;">
        <div style="background: #fef2f2; border: 1px solid #fee2e2; padding: 14px; border-radius: 8px; border-left: 4px solid #ef4444;">
          <div style="font-size: 11px; color: #991b1b; font-weight: 700; text-transform: uppercase; margin-bottom: 4px;">Competitor Vulnerability</div>
          <div style="font-size: 13px; line-height: 1.5; color: #7f1d1d; font-weight: 500;">{card['primary_weakness']}</div>
        </div>
        <div style="background: #f0fdf4; border: 1px solid #dcfce7; padding: 14px; border-radius: 8px; border-left: 4px solid #10b981;">
          <div style="font-size: 11px; color: #166534; font-weight: 700; text-transform: uppercase; margin-bottom: 4px;">SalesFlow AI Advantage</div>
          <div style="font-size: 13px; line-height: 1.5; color: #14532d; font-weight: 500;">{card['salesflow_advantage']}</div>
        </div>
      </div>
      <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px;">
        <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 12px; border-radius: 8px; border-top: 3px solid #0284c7;">
          <div style="font-size: 11px; color: #64748b; font-weight: 700;">MIGRATION SPEED</div>
          <div style="font-size: 13px; color: #0f172a; margin-top: 4px; font-weight: 600;">{card['migration_timeline']}</div>
        </div>
        <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 12px; border-radius: 8px; border-top: 3px solid #9333ea;">
          <div style="font-size: 11px; color: #64748b; font-weight: 700;">COST COMPARISON</div>
          <div style="font-size: 13px; color: #0f172a; margin-top: 4px; font-weight: 600;">{card['cost_comparison']}</div>
        </div>
        <div style="background: #f8fafc; border: 1px solid #e2e8f0; padding: 12px; border-radius: 8px; border-top: 3px solid #d97706;">
          <div style="font-size: 11px; color: #64748b; font-weight: 700;">KILLER CAPABILITY</div>
          <div style="font-size: 13px; color: #0f172a; margin-top: 4px; font-weight: 600;">{card['killer_feature']}</div>
        </div>
      </div>
    </div>
    """'''

assert old_battlecard in app_text, "old_battlecard not found"
app_text = app_text.replace(old_battlecard, new_battlecard, 1)

# Also ensure CSS forces all inputs, textareas, tables, code blocks, pre blocks, and markdown to light backgrounds
additional_light_rules = """
pre, code {
  background: #f1f5f9 !important;
  color: #0f172a !important;
  border: 1px solid #cbd5e1 !important;
}
.dataframe, table {
  background: #ffffff !important;
  color: #0f172a !important;
}
th {
  background: #f8fafc !important;
  color: #334155 !important;
}
td {
  background: #ffffff !important;
  color: #0f172a !important;
}
.label-wrap, .panel, .accordion {
  background: #ffffff !important;
  color: #0f172a !important;
}
"""

if "additional_light_rules" not in app_text:
    app_text = app_text.replace('CSS = """', 'CSS = """' + additional_light_rules)

with open('gradio_app.py', 'w', encoding='utf-8') as f:
    f.write(app_text)
print("gradio_app.py battlecard and CSS updated to light theme!")
