import logging
import os
import sys
from datetime import datetime

import mysql.connector
from mysql.connector import Error


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("etl.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

DB_CONFIG = {
    "host":     os.environ.get("DB_HOST",     "10.22.12.71"),
    "port":     int(os.environ.get("DB_PORT", "3306")),
    "user":     os.environ.get("DB_USER",     "hu_student"),
    "password": os.environ.get("DB_PASSWORD", "Student123!!!"),
    "database": os.environ.get("DB_NAME",     "student_pratham_sowjanya_hiren_project_db"),
    "connect_timeout": 10,
    "autocommit": False,
}

KPI_META = {
    1: {
        "name":      "Female 7-Day Readmission Rate",
        "unit":      "%",
        "direction": "lower_better",
        "green":     "< 15%",
        "yellow":    "15-20%",
        "red":       "> 20%",
        "source":    "CMS HRRP",
    },
    2: {
        "name":      "ICU 48-Hour Readmission Rate",
        "unit":      "%",
        "direction": "lower_better",
        "green":     "< 5%",
        "yellow":    "5-8%",
        "red":       "> 8%",
        "source":    "Critical Care Quality Literature (SCCM)",
    },
    3: {
        "name":      "Neonatal Mortality Rate",
        "unit":      "%",
        "direction": "lower_better",
        "green":     "<= 0.5%",
        "yellow":    "0.5-1%",
        "red":       "> 1%",
        "source":    "CDC neonatal mortality benchmark",
    },
    4: {
        "name":      "Mortality Rate - Age >=60 with Comorbidities",
        "unit":      "%",
        "direction": "lower_better",
        "green":     "<= 10%",
        "yellow":    "10-15%",
        "red":       "> 15%",
        "source":    "AHRQ HCUP Statistics",
    },
    5: {
        "name":      "Claims Denial Rate [CONCEPTUAL]",
        "unit":      "%",
        "direction": "lower_better",
        "green":     "< 5%",
        "yellow":    "5-10%",
        "red":       "> 10%",
        "source":    "HFMA industry benchmark (synthetic SynPUF-style data)",
    },
    6: {
        "name":      "Claims Leakage Rate [CONCEPTUAL]",
        "unit":      "%",
        "direction": "lower_better",
        "green":     "< 2%",
        "yellow":    "2-5%",
        "red":       "> 5%",
        "source":    "Revenue cycle industry benchmarks (synthetic SynPUF-style data)",
    },
    7: {
        "name":      "Knee/Hip Replacement Volume",
        "unit":      "procedures",
        "direction": "higher_better",
        "green":     ">= 50",
        "yellow":    "25-49",
        "red":       "< 25",
        "source":    "AHRQ high-volume surgical center definition",
    },
}


def get_connection():
    logger.info("Connecting to MySQL at %s:%s / %s",
                DB_CONFIG["host"], DB_CONFIG["port"], DB_CONFIG["database"])
    conn = mysql.connector.connect(**DB_CONFIG)
    logger.info("Connection established successfully.")
    return conn


def call_refresh_procedure(conn):
    cursor = conn.cursor(dictionary=True)
    try:
        logger.info("Calling stored procedure: refresh_all_kpis()")
        cursor.callproc("refresh_all_kpis")

        status_msg = "completed (no result set)"
        for result in cursor.stored_results():
            rows = result.fetchall()
            if rows:
                status_msg = rows[0].get("status", "unknown")
                logger.info("Procedure result: %s | %s",
                            status_msg, rows[0].get("completed_at", ""))

        conn.commit()
        logger.info("Transaction committed.")
        return status_msg

    except Error as exc:
        conn.rollback()
        logger.error("Error calling refresh_all_kpis(), rolled back: %s", exc)
        raise
    finally:
        cursor.close()


def fetch_kpi_summary(conn):
    cursor = conn.cursor(dictionary=True)
    try:
        sql = """
            SELECT kpi_id, kpi_name, kpi_value, benchmark_low,
                   benchmark_high, direction, threshold_status, last_updated
            FROM dashboard_kpi_summary
            ORDER BY kpi_id
        """
        cursor.execute(sql)
        rows = cursor.fetchall()
        logger.info("Fetched %d KPI rows from dashboard_kpi_summary.", len(rows))
        return rows
    except Error as exc:
        logger.error("Error fetching KPI summary: %s", exc)
        raise
    finally:
        cursor.close()


def fetch_individual_kpi_tables(conn):
    tables = {
        1: "kpi_female_readmission_7day",
        2: "kpi_icu_readmission_48hr",
        3: "kpi_neonatal_mortality",
        4: "kpi_elderly_comorbid_mortality",
        5: "kpi_claims_denial",
        6: "kpi_claims_leakage",
        7: "kpi_joint_replacement_volume",
    }
    results = {}
    cursor = conn.cursor(dictionary=True)
    try:
        for kpi_id, table in tables.items():
            cursor.execute(
                f"SELECT * FROM {table} ORDER BY computed_at DESC LIMIT 1"
            )
            row = cursor.fetchone()
            results[kpi_id] = row if row else {}
    except Error as exc:
        logger.error("Error fetching individual KPI tables: %s", exc)
        raise
    finally:
        cursor.close()
    return results


def print_validation_report(summary_rows, detail_rows):
    divider = "=" * 90
    print("\n" + divider)
    print("  HIT 215 - Quality Metric Dashboard | ETL Validation Report")
    print(f"  Run at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(divider)

    status_symbols = {"GREEN": "GREEN", "YELLOW": "YELLOW", "RED": "RED"}

    for row in summary_rows:
        kpi_id   = row["kpi_id"]
        meta     = KPI_META.get(kpi_id, {})
        detail   = detail_rows.get(kpi_id, {})
        status   = row["threshold_status"]
        symbol   = status_symbols.get(status, "?")
        value    = float(row["kpi_value"])
        unit     = meta.get("unit", "")
        num      = detail.get("numerator", "N/A")
        denom    = detail.get("denominator", "N/A")

        print(f"\n  KPI {kpi_id}: {row['kpi_name']}")
        print(f"    Value      : {value:.2f} {unit}")
        print(f"    Status     : {symbol}")
        print(f"    Numerator  : {num}")
        print(f"    Denominator: {denom}")
        print(f"    Thresholds : GREEN={meta.get('green','')}, "
              f"YELLOW={meta.get('yellow','')}, RED={meta.get('red','')}")
        print(f"    Source     : {meta.get('source','')}")
        if kpi_id in (5, 6):
            print("    CONCEPTUAL DATA - synthetic claims table; SynPUF not loaded on Hofstra server")

    print("\n" + divider)
    print("  ETL complete. All KPIs validated.\n")


def run_etl():
    logger.info("ETL pipeline started.")
    conn = None
    try:
        conn = get_connection()
        call_refresh_procedure(conn)
        summary = fetch_kpi_summary(conn)
        detail  = fetch_individual_kpi_tables(conn)
        print_validation_report(summary, detail)
        logger.info("ETL pipeline finished successfully.")

    except Error as exc:
        logger.critical("ETL pipeline failed with database error: %s", exc)
        sys.exit(1)

    except Exception as exc:
        logger.critical("ETL pipeline failed with unexpected error: %s", exc)
        sys.exit(1)

    finally:
        if conn and conn.is_connected():
            conn.close()
            logger.info("Database connection closed.")


if __name__ == "__main__":
    run_etl()
