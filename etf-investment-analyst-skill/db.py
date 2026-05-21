import sqlite3
import os
import shutil
from datetime import datetime

_WORKSPACE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(_WORKSPACE_ROOT, 'etf-analyst-data')
DB_PATH = os.path.join(DATA_DIR, 'etf_analysis.db')
BACKUP_DIR = os.path.join(DATA_DIR, 'backups')
MD_BACKUP_DIR = os.path.join(DATA_DIR, 'markdown')

CREATE_TABLE_SQL = '''
CREATE TABLE IF NOT EXISTS analysis_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    etf_code TEXT NOT NULL,
    etf_name TEXT NOT NULL,
    etf_type TEXT,
    analysis_time TEXT NOT NULL,
    current_price REAL,
    total_score REAL,
    risk_level TEXT,
    signal_type TEXT,
    recommendation TEXT,
    position_pct REAL,
    buy_price REAL,
    stop_loss_price REAL,
    take_profit_price REAL,
    macro_score INTEGER,
    industry_score INTEGER,
    valuation_score INTEGER,
    tech_score INTEGER,
    fund_score INTEGER,
    trend_score INTEGER,
    commentary TEXT
);
'''

CREATE_INDEX_SQL = '''
CREATE INDEX IF NOT EXISTS idx_etf_code ON analysis_records(etf_code);
CREATE INDEX IF NOT EXISTS idx_analysis_time ON analysis_records(analysis_time);
CREATE INDEX IF NOT EXISTS idx_recommendation ON analysis_records(recommendation);
'''


def init_db(db_path=None):
    if db_path is None:
        db_path = DB_PATH
    try:
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        conn = sqlite3.connect(db_path)
        conn.execute('PRAGMA journal_mode=WAL')
        cursor = conn.cursor()
        cursor.execute(CREATE_TABLE_SQL)
        for idx_sql in CREATE_INDEX_SQL.strip().split(';'):
            idx_sql = idx_sql.strip()
            if idx_sql:
                cursor.execute(idx_sql)
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Database init error: {e}")
        return False


def insert_record(record: dict, db_path=None):
    if db_path is None:
        db_path = DB_PATH
    try:
        if not os.path.exists(db_path):
            if not init_db(db_path):
                return None
        conn = sqlite3.connect(db_path)
        conn.execute('PRAGMA journal_mode=WAL')
        cursor = conn.cursor()

        cursor.execute(
            'SELECT id FROM analysis_records WHERE etf_code = ? ORDER BY analysis_time DESC',
            (record.get('etf_code'),)
        )
        existing_rows = cursor.fetchall()
        if existing_rows:
            for row in existing_rows:
                cursor.execute('DELETE FROM analysis_records WHERE id = ?', (row[0],))

        cursor.execute('''
            INSERT INTO analysis_records (
                etf_code, etf_name, etf_type, analysis_time, current_price,
                total_score, risk_level, signal_type, recommendation,
                position_pct, buy_price, stop_loss_price, take_profit_price,
                macro_score, industry_score, valuation_score, tech_score,
                fund_score, trend_score, commentary
            ) VALUES (
                :etf_code, :etf_name, :etf_type, :analysis_time, :current_price,
                :total_score, :risk_level, :signal_type, :recommendation,
                :position_pct, :buy_price, :stop_loss_price, :take_profit_price,
                :macro_score, :industry_score, :valuation_score, :tech_score,
                :fund_score, :trend_score, :commentary
            )
        ''', record)
        conn.commit()
        record_id = cursor.lastrowid

        cursor.execute('SELECT id FROM analysis_records WHERE id = ?', (record_id,))
        if cursor.fetchone():
            print(f"Record saved: ID={record_id}")
        else:
            print(f"Warning: Record verification failed for ID={record_id}")
            record_id = None

        conn.close()
        return record_id
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        return None
    except OSError as e:
        print(f"OS error (disk/permissions): {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def query_all(db_path=None, limit=100):
    if db_path is None:
        db_path = DB_PATH
    if not os.path.exists(db_path):
        return []
    try:
        conn = sqlite3.connect(db_path)
        conn.execute('PRAGMA journal_mode=WAL')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM analysis_records
            WHERE id IN (
                SELECT MAX(id) FROM analysis_records GROUP BY etf_code
            )
            ORDER BY total_score DESC
            LIMIT ?
        ''', (limit,))
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"Query error: {e}")
        return []


def query_by_code(etf_code, db_path=None, limit=50):
    if db_path is None:
        db_path = DB_PATH
    if not os.path.exists(db_path):
        return []
    try:
        conn = sqlite3.connect(db_path)
        conn.execute('PRAGMA journal_mode=WAL')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM analysis_records WHERE etf_code = ? ORDER BY analysis_time DESC LIMIT ?',
            (etf_code, limit)
        )
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"Query error: {e}")
        return []


def query_latest_per_etf(db_path=None, limit=100):
    if db_path is None:
        db_path = DB_PATH
    if not os.path.exists(db_path):
        return []
    try:
        conn = sqlite3.connect(db_path)
        conn.execute('PRAGMA journal_mode=WAL')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM analysis_records
            WHERE id IN (
                SELECT MAX(id) FROM analysis_records GROUP BY etf_code
            )
            ORDER BY total_score DESC
            LIMIT ?
        ''', (limit,))
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"Query error: {e}")
        return []


def query_etf_history(etf_code, db_path=None, limit=50):
    if db_path is None:
        db_path = DB_PATH
    if not os.path.exists(db_path):
        return []
    try:
        conn = sqlite3.connect(db_path)
        conn.execute('PRAGMA journal_mode=WAL')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM analysis_records WHERE etf_code = ? ORDER BY analysis_time DESC LIMIT ?',
            (etf_code, limit)
        )
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"Query error: {e}")
        return []


def get_stats(db_path=None):
    if db_path is None:
        db_path = DB_PATH
    if not os.path.exists(db_path):
        return {"total": 0, "buy_count": 0, "sell_count": 0, "hold_count": 0, "avg_score": 0}
    try:
        conn = sqlite3.connect(db_path)
        conn.execute('PRAGMA journal_mode=WAL')
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM analysis_records')
        total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM analysis_records WHERE recommendation IN ('适合建仓', '适合加仓')")
        buy_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM analysis_records WHERE recommendation IN ('建议减仓', '建议清仓')")
        sell_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM analysis_records WHERE recommendation = '持有观望'")
        hold_count = cursor.fetchone()[0]
        cursor.execute('SELECT AVG(total_score) FROM analysis_records')
        avg_score = cursor.fetchone()[0] or 0
        conn.close()
        return {
            "total": total,
            "buy_count": buy_count,
            "sell_count": sell_count,
            "hold_count": hold_count,
            "avg_score": round(avg_score, 1)
        }
    except Exception as e:
        print(f"Stats error: {e}")
        return {"total": 0, "buy_count": 0, "sell_count": 0, "hold_count": 0, "avg_score": 0}


def backup_db(db_path=None, backup_dir=None):
    if db_path is None:
        db_path = DB_PATH
    if backup_dir is None:
        backup_dir = BACKUP_DIR
    if not os.path.exists(db_path):
        return None
    try:
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = os.path.join(backup_dir, f'etf_analysis_{timestamp}.db')
        shutil.copy2(db_path, backup_path)
        print(f"Backup created: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"Backup error: {e}")
        return None


def repair_db(db_path=None):
    if db_path is None:
        db_path = DB_PATH
    try:
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            conn.execute('PRAGMA integrity_check')
            conn.execute('VACUUM')
            conn.close()
            print(f"Database repaired: {db_path}")
            return True
        else:
            return init_db(db_path)
    except Exception as e:
        print(f"Repair failed, reinitializing: {e}")
        if os.path.exists(db_path):
            os.remove(db_path)
        return init_db(db_path)


if __name__ == '__main__':
    init_db()
    print("ETF Analysis Database initialized successfully.")
    print(f"Database path: {DB_PATH}")
    print(f"Data directory: {DATA_DIR}")
    print(f"Backup directory: {BACKUP_DIR}")
    print(f"Markdown backup directory: {MD_BACKUP_DIR}")
    print()
    print("NOTE: Data is stored OUTSIDE the skill directory.")
    print("Reinstalling or updating the skill will NOT affect your data.")
