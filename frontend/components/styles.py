"""Minimal modern industrial UI styling for IOCL Energy & Throughput Portal."""

CUSTOM_CSS = """
<style>
  .stApp {
    background-color: #F8FAFC;
    color: #0B2545;
  }
  h1, h2, h3, h4 {
    color: #0B2545 !important;
    font-weight: 600 !important;
    letter-spacing: -0.01em;
  }
  .kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 3px solid #1D4ED8;
    border-radius: 6px;
    padding: 12px 14px;
    margin-bottom: 10px;
  }
  .kpi-label {
    font-size: 0.78rem;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    margin-bottom: 4px;
  }
  .kpi-value {
    font-size: 1.35rem;
    font-weight: 700;
    color: #0B2545;
  }
  .kpi-sub {
    font-size: 0.75rem;
    color: #64748B;
    margin-top: 2px;
  }
  .trace-box {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #1D4ED8;
    border-radius: 6px;
    padding: 14px 16px;
  }
</style>
"""
