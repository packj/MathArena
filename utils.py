from flask import session, redirect, url_for, render_template_string
import base64
import bcrypt
import os
import random
import re
import sqlalchemy
import zlib

CONTRIBUTION_SCALING_FACTOR = 0.25

MATHCOUNTS_FORMATS = ('sprint', 'target', 'team')
VALID_USER_TYPES = ('public', 'my_student', 'coach')
DEFAULT_MAX_PUBLIC_ACCOUNTS = 200


def ensure_password_hash_schema(conn):
    """Ensure users.password_hash exists (keeps legacy plaintext password column untouched)."""
    col = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM users LIKE 'password_hash'")).fetchone()
    if not col:
        conn.execute(sqlalchemy.text("ALTER TABLE users ADD COLUMN password_hash VARCHAR(255) DEFAULT NULL"))
        conn.commit()


def hash_password(plain: str) -> str:
    """Hash a plaintext password using bcrypt with a random per-password salt."""
    return bcrypt.hashpw(str(plain).encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plaintext password against a stored bcrypt hash."""
    if not plain or not hashed:
        return False
    try:
        return bcrypt.checkpw(str(plain).encode('utf-8'), str(hashed).encode('utf-8'))
    except (ValueError, TypeError):
        return False


def ensure_user_type_schema(conn):
    """Ensure users.user_type, users.requested_student, and app_settings table exist."""
    col_ut = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM users LIKE 'user_type'")).fetchone()
    if not col_ut:
        conn.execute(sqlalchemy.text(
            "ALTER TABLE users ADD COLUMN user_type VARCHAR(32) NOT NULL DEFAULT 'public'"
        ))
    col_req = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM users LIKE 'requested_student'")).fetchone()
    if not col_req:
        conn.execute(sqlalchemy.text(
            "ALTER TABLE users ADD COLUMN requested_student TINYINT(1) NOT NULL DEFAULT 0"
        ))
    conn.execute(sqlalchemy.text('''
        CREATE TABLE IF NOT EXISTS app_settings (
            setting_key VARCHAR(64) PRIMARY KEY,
            setting_value TEXT NOT NULL
        )
    '''))
    conn.execute(sqlalchemy.text('''
        INSERT IGNORE INTO app_settings (setting_key, setting_value)
        VALUES ('max_public_accounts', :val)
    '''), {'val': str(DEFAULT_MAX_PUBLIC_ACCOUNTS)})


def get_max_public_accounts(conn):
    """Return configured max number of public accounts (default 200)."""
    ensure_user_type_schema(conn)
    row = conn.execute(sqlalchemy.text(
        "SELECT setting_value FROM app_settings WHERE setting_key = 'max_public_accounts'"
    )).fetchone()
    try:
        return max(0, int(row[0])) if row else DEFAULT_MAX_PUBLIC_ACCOUNTS
    except (TypeError, ValueError):
        return DEFAULT_MAX_PUBLIC_ACCOUNTS


def set_max_public_accounts(conn, limit):
    """Persist max public accounts limit."""
    ensure_user_type_schema(conn)
    val = max(0, int(limit))
    conn.execute(sqlalchemy.text('''
        INSERT INTO app_settings (setting_key, setting_value)
        VALUES ('max_public_accounts', :val)
        ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value)
    '''), {'val': str(val)})


def count_public_accounts(conn):
    """Count current accounts with user_type='public' (excluding admin)."""
    ensure_user_type_schema(conn)
    row = conn.execute(sqlalchemy.text(
        "SELECT COUNT(*) FROM users WHERE user_type = 'public' AND username != 'admin'"
    )).fetchone()
    return int(row[0]) if row else 0


def get_user_type(conn_or_engine, username):
    """Return user_type ('admin', 'coach', 'my_student', or 'public') for username."""
    if not username:
        return 'public'
    if username == 'admin':
        return 'admin'
    query = sqlalchemy.text("SELECT user_type FROM users WHERE username = :u")
    try:
        if hasattr(conn_or_engine, 'connect'):
            with conn_or_engine.connect() as conn:
                ensure_user_type_schema(conn)
                row = conn.execute(query, {'u': username}).fetchone()
        else:
            ensure_user_type_schema(conn_or_engine)
            row = conn_or_engine.execute(query, {'u': username}).fetchone()
        val = (row[0] or 'public').strip().lower() if row else 'public'
        return val if val in VALID_USER_TYPES else 'public'
    except Exception as e:
        print(f"Error fetching user_type for {username}: {e}")
        return 'public'


def is_public_user(sql_db=None, username=None):
    """Return True if the active/specified user has type 'public'."""
    uname = username if username is not None else session.get('username')
    if not uname:
        return True
    if uname == 'admin':
        return False
    if sql_db is not None:
        ut = get_user_type(sql_db, uname)
        if username is None:
            session['user_type'] = ut
        return ut == 'public'
    return (session.get('user_type') or 'public') == 'public'


def is_coach_or_admin(sql_db=None, username=None):
    """Return True if the active/specified user is 'coach' or 'admin'."""
    uname = username if username is not None else session.get('username')
    if not uname:
        return False
    if uname == 'admin':
        return True
    if sql_db is not None:
        ut = get_user_type(sql_db, uname)
        if username is None:
            session['user_type'] = ut
        return ut in ('coach', 'admin')
    return (session.get('user_type') or 'public') in ('coach', 'admin')


def ensure_playlist_visibility_schema(conn_or_engine):
    """Ensure playlists.is_public exists. Defaults to 1 so existing playlists stay public."""
    def _ensure(conn):
        col = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM playlists LIKE 'is_public'")).fetchone()
        if not col:
            conn.execute(sqlalchemy.text("ALTER TABLE playlists ADD COLUMN is_public TINYINT(1) NOT NULL DEFAULT 1"))
            conn.commit()
    try:
        if hasattr(conn_or_engine, 'connect'):
            with conn_or_engine.connect() as conn:
                _ensure(conn)
        else:
            _ensure(conn_or_engine)
    except Exception as e:
        print(f"Error ensuring playlists.is_public column: {e}")


def can_view_playlist(viewer_username, created_by, is_public):
    """Return True if viewer may see/load a playlist (public, owner, or admin)."""
    if viewer_username == 'admin':
        return True
    if viewer_username and created_by == viewer_username:
        return True
    return bool(is_public)


def non_mathcounts_sql(alias=''):
    """SQL predicate excluding MATHCOUNTS formats (sprint, target, team)."""
    prefix = f"{alias}." if alias else ""
    return f"LOWER(COALESCE({prefix}format, '')) NOT IN ('sprint', 'target', 'team')"


def filter_has_mathcounts(filter_criteria):
    """Return True if a filter dict could match MATHCOUNTS problems."""
    if not filter_criteria:
        return False
    fmts = [str(f).strip().lower() for f in (filter_criteria.get('formats') or []) if str(f).strip()]
    if not fmts:
        return True
    return any(f in MATHCOUNTS_FORMATS for f in fmts)


def problem_ids_have_mathcounts(conn, problem_ids):
    """Return True if any ID in problem_ids is a MATHCOUNTS problem (sprint, target, team)."""
    clean_ids = [int(i) for i in (problem_ids or []) if str(i).strip().isdigit()]
    if not clean_ids:
        return False
    placeholders = ', '.join(f":p_{i}" for i in range(len(clean_ids)))
    params = {f"p_{i}": pid for i, pid in enumerate(clean_ids)}
    row = conn.execute(sqlalchemy.text(
        f"SELECT 1 FROM problems WHERE id IN ({placeholders}) "
        f"AND LOWER(COALESCE(format, '')) IN ('sprint', 'target', 'team') LIMIT 1"
    ), params).fetchone()
    return row is not None


def is_problem_mathcounts(conn, problem_id):
    """Return True if a single problem_id is a MATHCOUNTS problem."""
    if not problem_id:
        return False
    return problem_ids_have_mathcounts(conn, [problem_id])


def calculate_regular_points(question_number, level, problem_format, button_factor=2):
    """Calculate regular points for a problem given its metadata and button_factor."""
    level_factors = {"school": 1, "chapter": 2, "state": 3, "national": 4}
    level_factor = level_factors.get((level or '').lower(), 1)

    button_factors = {0: 0, 1: 1, 2: 1.5}
    button_multiplier = button_factors.get(button_factor, 0)

    target_factor = [8, 15, 10, 18, 14, 23, 16, 30]
    fmt = (problem_format or '').lower()

    if fmt == 'target' and 1 <= question_number <= len(target_factor):
        return target_factor[question_number - 1] * level_factor * button_multiplier
    elif fmt == 'team':
        return (question_number * 3 + 10) * level_factor * button_multiplier
    else:
        return (question_number + 5) * level_factor * button_multiplier


def ensure_contribution_tables(conn):
    """Ensure problem_contributions and contribution_ratings tables exist."""
    conn.execute(sqlalchemy.text('''
        CREATE TABLE IF NOT EXISTS problem_contributions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            problem_id INT NOT NULL,
            username VARCHAR(255) NOT NULL,
            contribution_type VARCHAR(20) NOT NULL,
            content TEXT NOT NULL,
            points_awarded INT NOT NULL DEFAULT 0,
            coach_reviewed TINYINT(1) NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_prob_type (problem_id, contribution_type)
        )
    '''))
    col_rev = conn.execute(sqlalchemy.text(
        "SHOW COLUMNS FROM problem_contributions LIKE 'coach_reviewed'"
    )).fetchone()
    if not col_rev:
        conn.execute(sqlalchemy.text(
            "ALTER TABLE problem_contributions ADD COLUMN coach_reviewed TINYINT(1) NOT NULL DEFAULT 0"
        ))
    conn.execute(sqlalchemy.text('''
        CREATE TABLE IF NOT EXISTS contribution_ratings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            contribution_id INT NOT NULL,
            username VARCHAR(255) NOT NULL,
            rating INT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY unique_contrib_user (contribution_id, username)
        )
    '''))


def _load_blacklisted_words():
    """Load obfuscated blacklisted words from blacklist.dat."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blacklist.dat')
    try:
        with open(path, 'r', encoding='ascii') as f:
            xored = base64.b64decode(f.read().strip())
        key = b'MathArenaFilterKey2026'
        compressed = bytes(b ^ key[i % len(key)] for i, b in enumerate(xored))
        raw = zlib.decompress(compressed).decode('utf-8')
        return {w.strip() for w in raw.splitlines() if w.strip()}
    except Exception as e:
        print(f"Error loading blacklist.dat: {e}")
        return set()


_BLACKLISTED_WORDS = _load_blacklisted_words()

_LEET_MAP = str.maketrans({
    '@': 'a', '4': 'a',
    '3': 'e',
    '1': 'i', '!': 'i',
    '0': 'o',
    '$': 's', '5': 's',
    '7': 't', '+': 't',
})


def _collapse_repeats(word):
    """Collapse 3+ consecutive identical letters (e.g. fuuuuck -> fuck) and 2+ for checking."""
    return re.sub(r'(.)\1{2,}', r'\1', word)


def contains_inappropriate_language(text):
    """Return True if text contains blacklisted/vulgar words."""
    if not text:
        return False

    lowered = text.lower()

    # Check raw alphanumeric word tokens
    raw_words = re.findall(r"[a-z]+", lowered)
    for w in raw_words:
        if w in _BLACKLISTED_WORDS or _collapse_repeats(w) in _BLACKLISTED_WORDS:
            return True

    # Check tokens that may use leetspeak / symbol substitutions (e.g. f@ck, sh1t, a$$)
    # Only consider tokens that contain at least one letter so pure math like "10/5" or "$40" is ignored.
    mixed_tokens = re.findall(r"[a-z0-9@$!+]+", lowered)
    for tok in mixed_tokens:
        if not re.search(r"[a-z]", tok):
            continue
        norm = tok.translate(_LEET_MAP)
        norm_alpha = re.sub(r"[^a-z]", "", norm)
        if norm_alpha in _BLACKLISTED_WORDS or _collapse_repeats(norm_alpha) in _BLACKLISTED_WORDS:
            return True

    return False


_SAFE_USERNAME_SUBSTRINGS = (
    'michelle', 'mitchell', 'marshall', 'shelly', 'shell', 'hello',
    'scrap', 'scrape', 'scunthorpe', 'cocktail', 'cockpit', 'hancock',
    'peacock', 'dickson',
    # Harmless English words/stems for 3-letter prefix checks
    'assembly', 'assemble', 'assert', 'assess', 'assign', 'assist',
    'associate', 'assoc', 'assort', 'assume', 'assure', 'asset', 'assay',
    'assassin', 'assault', 'title', 'titanic', 'titan', 'tito', 'titter',
    'cumul', 'cumber',
)


def contains_inappropriate_username(username):
    """Stricter check for usernames: catches concatenated words and leetspeak substrings."""
    if not username:
        return False
    if contains_inappropriate_language(username):
        return True

    cleaned = username.lower()
    for safe in _SAFE_USERNAME_SUBSTRINGS:
        cleaned = cleaned.replace(safe, ' ')

    norm_alpha = re.sub(r'[^a-z]', '', cleaned.translate(_LEET_MAP))
    collapsed = _collapse_repeats(norm_alpha)

    for w in _BLACKLISTED_WORDS:
        if len(w) >= 4 and (w in norm_alpha or w in collapsed):
            return True
        if len(w) == 3 and (norm_alpha.startswith(w) or collapsed.startswith(w)):
            return True
    return False

def login_required(f):
    def wrapper(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

def get_user_daily_stats(conn, username: str, today=None) -> dict:
    """
    Compute a user's 'problems solved today' (result == 2) and 'current day streak'
    (consecutive days in US Eastern Time with at least one logged attempt or
    completed practice test ending today or yesterday).
    Works with both MySQL and SQLite.
    """
    import datetime as _dt
    from zoneinfo import ZoneInfo

    et = ZoneInfo('America/New_York')

    def _to_et_date(ts):
        if ts is None:
            return None
        if isinstance(ts, _dt.datetime):
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=_dt.timezone.utc)
            return ts.astimezone(et).date()
        if isinstance(ts, _dt.date):
            return ts
        if isinstance(ts, str) and len(ts) >= 10:
            try:
                if len(ts) >= 19:
                    parsed = _dt.datetime.fromisoformat(ts[:19].replace(' ', 'T'))
                    return parsed.replace(tzinfo=_dt.timezone.utc).astimezone(et).date()
                return _dt.date.fromisoformat(ts[:10])
            except ValueError:
                return None
        return None

    stats = {'solved_today': 0, 'current_day_streak': 0}
    if not username:
        return stats
    today = today or _dt.datetime.now(et).date()
    tbl_name = f"results_{username}"
    try:
        inspector = sqlalchemy.inspect(conn)
        active_dates = set()
        solved_today = 0

        if inspector.has_table(tbl_name):
            rows = conn.execute(
                sqlalchemy.text(f"SELECT result, time FROM `{tbl_name}` WHERE time IS NOT NULL")
            ).fetchall()
            for res, ts in rows:
                d = _to_et_date(ts)
                if d is None:
                    continue
                active_dates.add(d)
                if d == today and res == 2:
                    solved_today += 1

        if inspector.has_table('practice_test_results'):
            pt_rows = conn.execute(
                sqlalchemy.text(
                    "SELECT completed_at FROM practice_test_results "
                    "WHERE username = :u AND completed_at IS NOT NULL"
                ),
                {'u': username},
            ).fetchall()
            for (ts,) in pt_rows:
                d = _to_et_date(ts)
                if d is not None:
                    active_dates.add(d)

        stats['solved_today'] = solved_today

        # Streak counts consecutive active days ending today (or yesterday if not yet active today)
        cursor = None
        if today in active_dates:
            cursor = today
        elif (today - _dt.timedelta(days=1)) in active_dates:
            cursor = today - _dt.timedelta(days=1)

        streak = 0
        while cursor is not None and cursor in active_dates:
            streak += 1
            cursor -= _dt.timedelta(days=1)
        stats['current_day_streak'] = streak
    except Exception as e:
        print(f"Error computing daily stats for {username}: {e}")
    return stats


def award_contribution_points(sql_db, username, points):
    """Award contribution points to a user."""
    try:
        with sql_db.connect() as conn:
            # Create the contribution_points table if it doesn't exist
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS contribution_points (
                    username VARCHAR(255) PRIMARY KEY,
                    points INT NOT NULL
                )
            '''))
            # Insert or update the user's points
            conn.execute(sqlalchemy.text('''
                INSERT INTO contribution_points (username, points)
                VALUES (:username, :points)
                ON DUPLICATE KEY UPDATE points = points + :points
            '''), {'username': username, 'points': points})
            conn.commit()
    except Exception as e:
        print(f"Error awarding contribution points: {e}")

import ast
import json
import math
import re

def normalize_math_answer(ans: str) -> str:
    """
    Normalizes a mathematical answer string for comparison:
    - Strips leading/trailing spaces and lowercases
    - Strips surrounding currency symbols ($) and percent (%)
    - Strips commas in numbers (e.g. 1,000 -> 1000)
    - Preserves mixed-number separation as a single space (e.g. 4  3 / 4 -> 4 3/4)
      without converting between mixed numbers and improper fractions (per MathCounts rules)
    - Normalizes a.m. / p.m. (e.g. 10:25 a.m. -> 10:25am)
    - Replaces LaTeX/Unicode commands: \pi/π -> pi, \sqrt/√ -> sqrt, \cdot/\times/·/× -> *
    - Removes other internal whitespace
    - Replaces implicit multiplication: 2pi -> 2*pi, 3sqrt(2) -> 3*sqrt(2)
    """
    if not ans:
        return ""
    s = str(ans).strip().lower()

    # Strip surrounding currency/units/percent symbols
    s = s.lstrip('$').rstrip('%').strip()

    # Strip commas in thousands-separated numbers (e.g., 1,000 -> 1000) without breaking tuples like (1,1)
    s = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', s)

    # Preserve mixed numbers in canonical "whole num/den" form without converting to improper fractions
    mixed_m = re.fullmatch(r'(-?\d+)\s+(\d+)\s*/\s*(\d+)', s)
    if mixed_m:
        return f"{mixed_m.group(1)} {mixed_m.group(2)}/{mixed_m.group(3)}"

    # Normalize a.m. / p.m.
    s = re.sub(r'(?<![a-z])([ap])\.m\.?', r'\1m', s)

    # Canonicalize common LaTeX and Unicode math symbols
    s = s.replace(r'\left', '').replace(r'\right', '')
    s = s.replace(r'\dfrac', r'\frac').replace(r'\tfrac', r'\frac')
    # Convert \sqrt{...} -> sqrt(...) before removing braces
    s = re.sub(r'\\sqrt\s*\{([^{}]+)\}', r'sqrt(\1)', s)
    # Convert \frac{num}{den} -> num/den (parenthesized if compound)
    for _ in range(3):
        def _frac_repl(m):
            num, den = m.group(1).strip(), m.group(2).strip()
            num_s = num if re.fullmatch(r'-?\d+(?:\.\d+)?', num) else f"({num})"
            den_s = den if re.fullmatch(r'-?\d+(?:\.\d+)?', den) else f"({den})"
            return f"{num_s}/{den_s}"
        new_s = re.sub(r'\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}', _frac_repl, s)
        if new_s == s:
            break
        s = new_s
    s = s.replace(r'\pi', 'pi')
    s = s.replace('π', 'pi')
    s = s.replace(r'\sqrt', 'sqrt')
    s = s.replace('√', 'sqrt')
    s = s.replace(r'\cdot', '*')
    s = s.replace('·', '*')
    s = s.replace(r'\times', '*')
    s = s.replace('×', '*')

    # Remove all internal whitespace
    s = re.sub(r'\s+', '', s)

    # Canonicalize implicit multiplication with pi and sqrt
    s = re.sub(r'(\d)(pi|sqrt)', r'\1*\2', s)

    # Canonicalize leading decimal point: .3 -> 0.3, -.3 -> -0.3
    s = re.sub(r'(?<![\d.])\.(\d)', r'0.\1', s)

    return s


def is_unambiguous_math_answer(ans: str) -> bool:
    """
    Returns True if an answer is non-ambiguous:
    e.g. an integer (42, -5), a decimal (5.82, 0.32, .3), or a simple fraction (4/5, -13/16),
    with optional $, %, or commas.
    Ambiguous answers like expressions (3*sqrt(2), 4+3i, 9\\pi, tuples, equations) return False.
    """
    if not ans:
        return False
    s = str(ans).strip().lower()
    s = s.lstrip('$').rstrip('%')
    s = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', s)
    s = re.sub(r'\s+', '', s)
    # Integer or decimal (including leading decimal like .3 or -.3)
    if re.fullmatch(r'-?(?:\d+(?:\.\d+)?|\.\d+)', s):
        return True
    # Simple fraction a/b
    if re.fullmatch(r'-?\d+/\d+', s):
        return True
    return False


def is_auto_gradable_answer(ans: str) -> bool:
    """
    Returns True if a non-matching student submission can be confidently auto-scored
    as incorrect without falling back to self-grading:
    - Any unambiguous math answer (integers, decimals, simple fractions)
    - Constant numeric expressions parseable by _parse_numeric_value (sqrt, pi, powers)
    - Coordinate tuples / ordered pairs like (1, 1) or (-2, 3)
    - Times like 2:05, 10:25 a.m., 4:16 p.m.
    - Single words or letters like Tuesday, B, east

    Leaves algebraic expressions, dates, comma-separated lists, and subscripted
    base-n answers (e.g. 1100_3) for self-grading.
    """
    if not ans:
        return False
    if is_unambiguous_math_answer(ans):
        return True
    norm = normalize_math_answer(ans)
    if not norm:
        return False
    if _parse_numeric_value(norm) is not None:
        return True
    if re.fullmatch(r'\([^()]+,[^()]+\)', norm):
        return True
    if re.fullmatch(r'\d{1,2}:\d{2}(am|pm)?', norm):
        return True
    if re.fullmatch(r'[a-z]+', norm):
        return True
    return False


def _eval_math_ast(node):
    """Safely evaluate a whitelisted AST node for constant math expressions."""
    if isinstance(node, ast.Expression):
        return _eval_math_ast(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)
        raise ValueError("Unsupported constant")
    if isinstance(node, ast.Name):
        if node.id == 'pi':
            return math.pi
        raise ValueError(f"Unsupported identifier: {node.id}")
    if isinstance(node, ast.UnaryOp):
        val = _eval_math_ast(node.operand)
        if isinstance(node.op, ast.UAdd):
            return +val
        if isinstance(node.op, ast.USub):
            return -val
        raise ValueError("Unsupported unary operator")
    if isinstance(node, ast.BinOp):
        left = _eval_math_ast(node.left)
        right = _eval_math_ast(node.right)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            if right == 0:
                raise ValueError("Division by zero")
            return left / right
        if isinstance(node.op, ast.Pow):
            if abs(right) > 1000 or (abs(left) > 1000 and abs(right) > 100):
                raise ValueError("Exponent too large")
            if left < 0 and not float(right).is_integer():
                raise ValueError("Negative base with non-integer exponent")
            return left ** right
        raise ValueError("Unsupported binary operator")
    if isinstance(node, ast.Call):
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == 'sqrt'
            and len(node.args) == 1
            and not node.keywords
        ):
            arg = _eval_math_ast(node.args[0])
            if arg < 0:
                raise ValueError("sqrt of negative number")
            return math.sqrt(arg)
        raise ValueError("Unsupported function call")
    raise ValueError(f"Unsupported AST node: {type(node).__name__}")


def _parse_numeric_value(s: str):
    """
    Parses a normalized string into float if it is a constant numeric expression
    (numbers, fractions, +, -, *, /, ^, parentheses, sqrt(...), and pi).
    """
    if not s:
        return None
    clean = s.lstrip('$').rstrip('%')
    clean = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', clean)
    clean = re.sub(r'\s+', '', clean)
    if not clean or '_' in clean:
        return None

    # Fast path for plain integers/decimals
    if re.fullmatch(r'-?(?:\d+(?:\.\d+)?|\.\d+)', clean):
        try:
            val = float(clean)
            return val if math.isfinite(val) else None
        except Exception:
            return None

    # Prepare expression for Python AST parsing
    expr = clean.replace('^', '**')
    # Normalize sqrt13 -> sqrt(13)
    expr = re.sub(r'sqrt(\d+(?:\.\d+)?)', r'sqrt(\1)', expr)
    # Insert implicit multiplication:
    # 2(3+1) -> 2*(3+1), (2)(3) -> (2)*(3)
    expr = re.sub(r'(\d|\))(\()', r'\1*\2', expr)
    # 3pi -> 3*pi, (1+sqrt(2))pi -> (1+sqrt(2))*pi, )sqrt(2) -> )*sqrt(2)
    expr = re.sub(r'(\d|\))(pi|sqrt)', r'\1*\2', expr)
    # pi2 -> pi*2, pi(3) -> pi*(3), pipi -> pi*pi
    expr = re.sub(r'(pi)(\d|\(|sqrt|pi)', r'\1*\2', expr)

    try:
        tree = ast.parse(expr, mode='eval')
        val = _eval_math_ast(tree)
        return val if math.isfinite(val) else None
    except Exception:
        return None


def collect_answer_candidates(true_answer: str = None, accepted_answers_json: str = None) -> list:
    """
    Collect non-empty candidate answer strings from true_answer and accepted_answers_json.
    """
    candidates = []
    seen = set()

    def _add(val):
        if val is None:
            return
        s = str(val).strip()
        if s and s not in seen:
            seen.add(s)
            candidates.append(s)

    _add(true_answer)
    if accepted_answers_json and str(accepted_answers_json).strip():
        try:
            parsed = json.loads(accepted_answers_json)
            if isinstance(parsed, list):
                for item in parsed:
                    _add(item)
            elif isinstance(parsed, str):
                _add(parsed)
        except Exception:
            _add(accepted_answers_json)

    return candidates


def evaluate_submission(user_answer: str, true_answer: str = None, accepted_answers_json: str = None) -> dict:
    """
    Evaluate a student's submission against true_answer and accepted_answers_json.
    Returns a dict with:
      - candidates: deduplicated list of accepted answer strings
      - matched: True if user_answer matches any candidate
      - is_unambiguous: True if any candidate is unambiguous (int/decimal/simple fraction)
      - can_auto_grade: True if a mismatch can be auto-graded as incorrect
    """
    candidates = collect_answer_candidates(true_answer, accepted_answers_json)
    matched = bool(candidates) and check_answer_match(user_answer, accepted_answers_json, true_answer)
    is_unambiguous = any(is_unambiguous_math_answer(c) for c in candidates) if candidates else False
    can_auto_grade = any(is_auto_gradable_answer(c) for c in candidates) if candidates else False
    return {
        'candidates': candidates,
        'matched': matched,
        'is_unambiguous': is_unambiguous,
        'can_auto_grade': can_auto_grade,
    }


def check_answer_match(user_answer: str, accepted_answers_json: str, true_answer: str = None) -> bool:
    """
    Checks if user_answer matches any accepted answer for a problem.
    For unambiguous answers (integers, decimals, simple fractions), requires an exact
    normalized match so unevaluated expressions (e.g. 3^4-4^3 for 17) and unreduced
    fractions (e.g. 8/6 for 4/3) are not accepted.
    For ambiguous/expression answers (e.g. sqrt(2)/2, 32pi-64), also allows
    equivalent constant numeric representations.
    """
    norm_user = normalize_math_answer(user_answer)
    if not norm_user:
        return False

    candidates = collect_answer_candidates(true_answer, accepted_answers_json)

    user_val = None
    user_val_computed = False

    for cand in candidates:
        norm_cand = normalize_math_answer(cand)
        if norm_cand == norm_user:
            return True
        if is_unambiguous_math_answer(cand):
            continue
        if not user_val_computed:
            user_val = _parse_numeric_value(norm_user)
            user_val_computed = True
        if user_val is not None:
            cand_val = _parse_numeric_value(norm_cand)
            if cand_val is not None and abs(user_val - cand_val) <= 1e-9 * max(1.0, abs(user_val), abs(cand_val)):
                return True

    return False



def fetch_problems_by_filter(sql_db, filter_criteria, room_id=None, exclude_mathcounts=False):
    """
    Fetch problem IDs from the database based on the given filter criteria.

    Args:
        sql_db: Connection to the database.
        filter_criteria (dict): The filter criteria to apply.
        room_id (int, optional): The ID of the room, used as a seed for shuffling. Defaults to None.
        exclude_mathcounts (bool, optional): If True, always exclude sprint/target/team problems.

    Returns:
        problem_ids (list): A list of problem IDs that match the filter criteria.
    """
    try:
        with sql_db.connect() as conn:
            query = '''
                SELECT id FROM problems
                WHERE year BETWEEN :start_year AND :end_year
            '''
            params = {
                'start_year': filter_criteria['start_year'],
                'end_year': filter_criteria['end_year'],
                'start_question': filter_criteria['start_question'],
                'end_question': filter_criteria['end_question'],
            }

            if exclude_mathcounts:
                query += f" AND {non_mathcounts_sql()}"

            if filter_criteria.get('formats'):
                query += " AND format IN :formats"
                params['formats'] = tuple(filter_criteria['formats'])

            if filter_criteria.get('levels'):
                query += " AND (level IN :levels OR level IS NULL OR level = '')"
                params['levels'] = tuple(filter_criteria['levels'])

            if filter_criteria.get('classifications'):
                query += " AND classification IN :classifications"
                params['classifications'] = tuple(filter_criteria['classifications'])

            if filter_criteria.get('tags'):
                tag_conditions = []
                for i, tag in enumerate(filter_criteria['tags']):
                    tag_param = f"tag_{i}"
                    tag_conditions.append(f"tags LIKE :{tag_param}")
                    params[tag_param] = f"%{tag}%"
                query += f" AND ({' OR '.join(tag_conditions)})"

            query += " AND question_number BETWEEN :start_question AND :end_question"

            if filter_criteria.get('even_only') and not filter_criteria.get('odd_only'):
                query += " AND CAST(question_number AS UNSIGNED) % 2 = 0"
            elif filter_criteria.get('odd_only') and not filter_criteria.get('even_only'):
                query += " AND CAST(question_number AS UNSIGNED) % 2 != 0"
            elif filter_criteria.get('even_only') and filter_criteria.get('odd_only'):
                query += " AND 1=0"  # Return no results if both are checked

            # Add sorting logic for deterministic results
            query += " ORDER BY CAST(question_number AS UNSIGNED), id"

            # Execute the query
            result = conn.execute(sqlalchemy.text(query), params).fetchall()

            if not result:
                print("No problems found matching the filter criteria.")

            problem_ids = [row[0] for row in result]

            # Shuffle the problem IDs in Python if shuffle is enabled
            if filter_criteria.get('shuffle', False):
                if room_id is not None:
                    random.Random(room_id).shuffle(problem_ids)
                else:
                    # Fallback for contexts where room_id is not available
                    random.shuffle(problem_ids)

    except Exception as e:
        print(f"Error fetching problems by filter: {e}")
        problem_ids = []
    return problem_ids


def get_problem_filter_options(sql_db, exclude_mathcounts=False):
    """Return distinct non-empty formats and levels from `problems` for filter/playlist UIs."""
    default_formats = [] if exclude_mathcounts else ['sprint', 'target', 'team']
    default_levels = ['school', 'chapter', 'state', 'national']
    mc_clause = f" AND {non_mathcounts_sql()}" if exclude_mathcounts else ""
    try:
        with sql_db.connect() as conn:
            fmt_rows = conn.execute(sqlalchemy.text(f'''
                SELECT DISTINCT format FROM problems
                WHERE format IS NOT NULL AND TRIM(format) != ''{mc_clause}
                ORDER BY format ASC
            ''')).fetchall()
            lvl_rows = conn.execute(sqlalchemy.text(f'''
                SELECT DISTINCT level FROM problems
                WHERE level IS NOT NULL AND TRIM(level) != ''{mc_clause}
                ORDER BY level ASC
            ''')).fetchall()
        formats = [str(r[0]).strip() for r in fmt_rows] or default_formats
        levels = [str(r[0]).strip() for r in lvl_rows] or default_levels
        return formats, levels
    except Exception as e:
        print(f"Error fetching problem filter options: {e}")
        return default_formats, default_levels


def get_available_exams(sql_db, exclude_mathcounts=False):
    """Return grouped available exams (format, level, year, count) from `problems`."""
    mc_clause = f" AND {non_mathcounts_sql()}" if exclude_mathcounts else ""
    fmt_labels = {
        'mock': 'Iroquois Mock',
        'sprint': 'Mathcounts Sprint',
        'target': 'Mathcounts Target',
        'team': 'Mathcounts Team',
        'amc': 'AMC',
        'aime': 'AIME',
        'vamo_individual': 'VAMO Individual',
        'vamo_team': 'VAMO Team',
    }
    lvl_labels = {
        'school': 'School',
        'chapter': 'Chapter',
        'state': 'State',
        'national': 'National',
        '1': 'I',
        '2': 'II',
        '8': '8',
        '10a': '10A',
        '10b': '10B',
        '12a': '12A',
        '12b': '12B',
    }
    fmt_order = {'amc': 0, 'aime': 1, 'vamo_individual': 2, 'vamo_team': 3, 'sprint': 4, 'target': 5, 'team': 6, 'mock': 7}
    lvl_order = {
        '8': 0, '10a': 1, '10b': 2, '12a': 3, '12b': 4,
        '1': 0, '2': 1,
        'school': 0, 'chapter': 1, 'state': 2, 'national': 3,
    }
    try:
        with sql_db.connect() as conn:
            rows = conn.execute(sqlalchemy.text(f'''
                SELECT TRIM(format), COALESCE(TRIM(level), ''), year, COUNT(*) AS cnt
                FROM problems
                WHERE format IS NOT NULL AND TRIM(format) != ''
                  AND year IS NOT NULL{mc_clause}
                GROUP BY TRIM(format), COALESCE(TRIM(level), ''), year
                ORDER BY TRIM(format) ASC, COALESCE(TRIM(level), '') ASC, year DESC
            ''')).fetchall()

        groups = {}
        for fmt, lvl, yr, cnt in rows:
            fmt_s = str(fmt).strip()
            lvl_s = str(lvl).strip()
            try:
                yr_int = int(yr)
            except (TypeError, ValueError):
                continue
            key = (fmt_s.lower(), lvl_s.lower())
            if key not in groups:
                f_name = fmt_labels.get(fmt_s.lower(), fmt_s.capitalize())
                l_name = lvl_labels.get(lvl_s.lower(), lvl_s.capitalize()) if lvl_s else ''
                if fmt_s.lower() in ('amc', 'aime') and l_name:
                    label = f"{f_name} {l_name}"
                elif l_name:
                    label = f"{f_name} — {l_name}"
                else:
                    label = f_name
                groups[key] = {
                    'format': fmt_s,
                    'level': lvl_s,
                    'label': label,
                    'years': [],
                    'exam_count': 0,
                    'problem_count': 0,
                }
            groups[key]['years'].append({'year': yr_int, 'count': int(cnt)})
            groups[key]['exam_count'] += 1
            groups[key]['problem_count'] += int(cnt)

        result = list(groups.values())
        for g in result:
            g['years'].sort(key=lambda y: y['year'], reverse=True)
        result.sort(key=lambda g: (
            fmt_order.get(g['format'].lower(), 99),
            g['format'].lower(),
            lvl_order.get(g['level'].lower(), 99),
            g['level'].lower(),
        ))
        return result
    except Exception as e:
        print(f"Error fetching available exams: {e}")
        return []


def get_all_filters(sql_db, exclude_mathcounts=False):
    try:
        with sql_db.connect() as conn:
            # Fetch all usernames from the filters table that start with an underscore and sort them alphabetically
            rows = conn.execute(sqlalchemy.text('''
                SELECT DISTINCT username FROM filters WHERE username LIKE '\\_%' ORDER BY username ASC
            ''')).fetchall()
            if not exclude_mathcounts:
                return rows
            filtered = []
            for row in rows:
                fname = row[0]
                frow = conn.execute(sqlalchemy.text('''
                    SELECT formats FROM filters
                    WHERE TRIM(username) = TRIM(:u)
                    ORDER BY id DESC LIMIT 1
                '''), {'u': fname}).fetchone()
                raw_fmts = (frow[0] or '').strip() if frow else ''
                fmts = [f.strip().lower() for f in raw_fmts.split(',') if f.strip()]
                # Exclude if empty (all formats) or includes any Mathcounts format
                if not fmts or any(f in MATHCOUNTS_FORMATS for f in fmts):
                    continue
                filtered.append(row)
            return filtered
    except Exception as e:
        print(f"Error fetching filters: {e}")
        return []

def get_sorted_tag_set1(conn):
    # Fetch all unique tags from the database
    results = conn.execute(sqlalchemy.text('''
        SELECT DISTINCT tags FROM problems
    ''')).fetchall()

    # Split and collect unique tags, separating them by commas
    tag_set = set()
    for row in results:
        if (row[0]):
            cleaned_tags = row[0].replace('[', '').replace(']', '').replace("`", '')
            tag_set.update(tag.strip() for tag in cleaned_tags.split(',') if tag.strip())  # Exclude empty tags
    tags = sorted(tag_set)
    return tags

def get_sorted_tag_set(sql_db):
    try:
        with sql_db.connect() as conn:
            # Fetch all unique tags from the database
            results = conn.execute(sqlalchemy.text('''
                SELECT DISTINCT tags FROM problems
            ''')).fetchall()

            # Split and collect unique tags, separating them by commas
            tag_set = set()
            for row in results:
                if row[0]:
                    cleaned_tags = row[0].replace('[', '').replace(']', '').replace("`", '')
                    tag_set.update(tag.strip() for tag in cleaned_tags.split(',') if tag.strip())  # Exclude empty tags

            tags = sorted(tag_set)
    except Exception as e:
        print(f"Error fetching tags: {e}")
        tags = []
    return tags
