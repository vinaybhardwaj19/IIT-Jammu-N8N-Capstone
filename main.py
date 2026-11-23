"""
SalesAI SDR & SalesFlow AI — Main Entry Point
==============================================
IIT Jammu Summer School 2026 | Capstone Project | Vinay Bhardwaj

Unified entry point supporting:
  python main.py              → Launch Web Dashboard (7860) & REST API (8000)
  python main.py --both       → Start Gradio UI (7860) + FastAPI Backend (8000)
  python main.py --demo       → Run Capstone Demonstration Scenarios
  python main.py --cli        → Interactive Terminal Mode
  python main.py --test       → Run Full System Diagnostic & Test Suite
  python main.py --api        → Start FastAPI backend only (8000)
  python main.py --pipeline   → Run full pipeline for all demo leads
"""

import os
import sys
import argparse
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

TAB2_PATH = os.path.join(ROOT, "Tab2_SalesAI_Agents")
TAB2_SRC = os.path.join(TAB2_PATH, "src")
if TAB2_PATH not in sys.path:
    sys.path.insert(0, TAB2_PATH)
if TAB2_SRC not in sys.path:
    sys.path.insert(0, TAB2_SRC)

# Fix Windows console encoding
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def run_demo():
    """Run Capstone Demonstration Scenarios using the master orchestrator."""
    from Tab2_SalesAI_Agents.main import SalesAIOrchestrator, DEMO_LEADS, print_banner
    print_banner()
    orchestrator = SalesAIOrchestrator()
    print("\n🎯 Running Capstone Demonstration Scenarios with sample leads...\n")
    orchestrator.run_full_pipeline(DEMO_LEADS[0])
    print("\n" + "=" * 65)
    print("  Scenario Demonstration complete!")
    print("=" * 65 + "\n")


def run_tests():
    """Run system diagnostic and pytest test suite."""
    from launch import run_quick_test
    print("\n" + "=" * 65)
    print("  STEP 1: Quick System Health Check")
    print("=" * 65)
    health_ok = run_quick_test()
    if not health_ok:
        print("\n⚠️ System health check reported issues.")

    print("\n" + "=" * 65)
    print("  STEP 2: Pytest Full Test Suite (16 Platform & Loop Tests)")
    print("=" * 65 + "\n")
    ret = subprocess.run([sys.executable, "-m", "pytest", "tests", "-v"], cwd=ROOT)
    return ret.returncode == 0 and health_ok


def main():
    parser = argparse.ArgumentParser(description="SalesAI SDR & SalesFlow AI Launcher")
    parser.add_argument("--demo", action="store_true", help="Run Capstone demonstration scenarios")
    parser.add_argument("--pipeline", action="store_true", help="Run full pipeline for all demo leads")
    parser.add_argument("--cli", "--chat", action="store_true", dest="cli", help="Interactive terminal chat mode")
    parser.add_argument("--test", action="store_true", help="Run full test suite and health check")
    parser.add_argument("--api", action="store_true", help="Start FastAPI REST backend only (port 8000)")
    parser.add_argument("--both", action="store_true", help="Start Gradio UI + FastAPI backend simultaneously")
    parser.add_argument("--share", action="store_true", help="Generate public URL for external evaluation")
    parser.add_argument("--gradio-port", type=int, default=7860)
    parser.add_argument("--api-port", type=int, default=8000)
    args = parser.parse_args()

    if args.demo:
        run_demo()
    elif args.pipeline:
        from Tab2_SalesAI_Agents.main import SalesAIOrchestrator, DEMO_LEADS, print_banner
        print_banner()
        orchestrator = SalesAIOrchestrator()
        for lead in DEMO_LEADS:
            orchestrator.run_full_pipeline(lead)
    elif args.cli:
        from Tab2_SalesAI_Agents.main import SalesAIOrchestrator, print_banner
        print_banner()
        orchestrator = SalesAIOrchestrator()
        orchestrator.interactive_chat()
    elif args.test:
        success = run_tests()
        sys.exit(0 if success else 1)
    elif args.api:
        from launch import start_api
        start_api(args.api_port)
    elif args.both:
        from launch import start_both
        start_both(args.gradio_port, args.api_port, share=args.share)
    else:
        # Default behavior: start both Gradio UI and FastAPI backend
        from launch import print_banner, start_both
        print_banner()
        print("\n🚀 Starting SalesAI SDR Platform (Web Dashboard + REST API)...")
        print(f"   🌐 Web Dashboard : http://localhost:{args.gradio_port}")
        print(f"   📖 API Docs      : http://localhost:{args.api_port}/docs")
        print(f"   ⚡ N8N Webhook   : http://localhost:{args.api_port}/webhook/n8n")
        print(f"   💓 Health Check  : http://localhost:{args.api_port}/health\n")
        start_both(args.gradio_port, args.api_port, share=args.share)


if __name__ == "__main__":
    main()
