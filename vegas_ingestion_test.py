# Guru Codex Seal v1.0 ⟡GK⟡ | GKCI-2025-7F3A2E
# Project: Vegas 2.2 | File: vegas_ingestion_test.py | Version: 1.0
# Oath: Through every line, leave the world lighter than before.

import traceback
from datetime import datetime

from src.core.database import fetch_one, fetch_all, execute
from src.core.isin_resolver import isin_to_ticker
from src.ingest.ingest_daily import ingest_daily
from src.ingest.ingest_intraday import ingest_intraday
from src.ingest.ingest_fundamentals import ingest_fundamentals
from src.ingest.ingest_dividends import ingest_dividends_for_isin
#from src.ingest.ingest_dividends import ingest_dividends
from src.ingest.ingest_etf import ingest_etf
#from src.ingest.ingest_qscore_preprocess import qscore_preprocess
from src.ingest.ingest_qscore_preprocess import ingest_qscore_preprocess
from src.ingest.ingest_qscore_compute import ingest_qscore_compute


# ----------------------------------------
# TEST CONFIGURATION
# ----------------------------------------
TEST_ISINS = {
    "AAPL": "US0378331005",
    "SPY":  "US78462F1030",
    "GOLD": "IG-GOLD",
}

TEST_UNIVERSE = "TEST_INGEST"


# ----------------------------------------
# UTIL HELPERS
# ----------------------------------------
def ok(msg):
    print(f"[PASS] {msg}")

def fail(msg):
    print(f"[FAIL] {msg}")

def sep():
    print("\n" + "-" * 60 + "\n")


# ----------------------------------------
# TEST: database + resolver
# ----------------------------------------
def test_symbol_catalog():
    try:
        for name, isin in TEST_ISINS.items():
            t = isin_to_ticker(isin)
            if not t:
                return fail(f"symbol_catalog: ISIN {isin} missing")
        ok("symbol_catalog resolution OK")
    except Exception as e:
        fail(f"symbol_catalog error: {e}")
        traceback.print_exc()


# ----------------------------------------
# TEST: daily ingestion
# ----------------------------------------
def test_daily():
    try:
        r = ingest_daily(TEST_ISINS["AAPL"])
        if r["inserted"] <= 0:
            return fail("daily ingestion inserted 0 rows")
        ok(f"daily ingestion OK ({r['inserted']} rows)")
    except Exception as e:
        fail(f"daily ingestion error: {e}")
        traceback.print_exc()


# ----------------------------------------
# TEST: intraday ingestion
# ----------------------------------------
def test_intraday():
    try:
        r = ingest_intraday(TEST_ISINS["AAPL"], interval="5min")
        if r["inserted"] <= 0:
            return fail("intraday ingestion inserted 0 rows")
        ok(f"intraday ingestion OK ({r['inserted']} rows)")
    except Exception as e:
        fail(f"intraday ingestion error: {e}")
        traceback.print_exc()


# ----------------------------------------
# TEST: fundamentals ingestion
# ----------------------------------------
def test_fundamentals():
    try:
        r = ingest_fundamentals(TEST_ISINS["AAPL"])
        if r["inserted"] <= 0:
            return fail("fundamentals ingestion inserted 0 rows")
        ok(f"fundamentals ingestion OK ({r['inserted']} records)")
    except Exception as e:
        fail(f"fundamentals ingestion error: {e}")
        traceback.print_exc()


# ----------------------------------------
# TEST: dividends ingestion
# ----------------------------------------
def test_dividends():
    try:
        r = ingest_dividends_for_isin(TEST_ISINS["AAPL"])
        # Dividends can legitimately be 0 for certain periods, so only test no-error:
        ok("dividends ingestion OK")
    except Exception as e:
        fail(f"dividends ingestion error: {e}")
        traceback.print_exc()


# ----------------------------------------
# TEST: ETF constituents ingestion
# ----------------------------------------
def test_etf():
    try:
        r = ingest_etf(TEST_ISINS["SPY"])
        ok("ETF constituents ingestion OK")
    except Exception as e:
        fail(f"ETF ingestion error: {e}")
        traceback.print_exc()


# ----------------------------------------
# TEST: QScore preprocessing
# ----------------------------------------
def test_qscore_pre():
    try:
        r = qscore_preprocess(TEST_ISINS["AAPL"])
        ok(f"QScore preprocess OK ({r} rows)")
    except Exception as e:
        fail(f"QScore preprocess error: {e}")
        traceback.print_exc()


# ----------------------------------------
# TEST: QScore compute
# ----------------------------------------
def test_qscore_compute_f():
    try:
        r = qscore_compute(TEST_ISINS["AAPL"])
        ok("QScore compute OK")
    except Exception as e:
        fail(f"QScore compute error: {e}")
        traceback.print_exc()


# ----------------------------------------
# MASTER TEST RUNNER
# ----------------------------------------
def run_all_tests():
    sep()
    print("VEGAS 2.2 INGESTION TEST SUITE")
    print(f"Started: {datetime.now()}")
    sep()

    test_symbol_catalog()
    test_daily()
    test_intraday()
    test_fundamentals()
    test_dividends()
   # test_etf()
   # test_qscore_pre()
   # test_qscore_compute_f()

    sep()
    print("TEST SUITE COMPLETE")
    sep()


if __name__ == "__main__":
    run_all_tests()
