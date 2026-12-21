"""Populate `problems.link` with Iroquois MathCounts YouTube video links.

Run on the target environment (e.g. ec2 ~/MathArena) with MATHARENA_DB_PASSWORD set:
    MATHARENA_DB_PASSWORD=<password> python3 update_iroquois_links.py
"""

import os
import sys
from sqlalchemy import text
import db_aws


def _sec(timestamp: str) -> int:
    minutes, seconds = map(int, timestamp.split(':'))
    return minutes * 60 + seconds


def build_updates():
    updates = []

    p2026_1 = {
        1: '1:56', 2: '3:29', 3: '4:16', 4: '5:38', 5: '6:19',
        6: '7:12', 7: '8:21', 8: '9:16', 9: '10:28', 10: '15:54',
    }
    for q, t in p2026_1.items():
        updates.append(('2026', 'state', 'sprint', q, f'https://youtu.be/UP-zUoUahyM?t={_sec(t)}'))

    p2026_2 = {
        11: '0:30', 12: '2:59', 13: '3:56', 14: '6:02', 15: '9:32',
        16: '12:23', 17: '14:14', 18: '23:49', 19: '24:40', 20: '28:07',
    }
    for q, t in p2026_2.items():
        updates.append(('2026', 'state', 'sprint', q, f'https://youtu.be/cnjY9z-8v6s?t={_sec(t)}'))

    p2026_3 = {
        21: '0:18', 22: '2:23', 23: '5:54', 24: '8:38', 25: '10:12',
        26: '13:30', 27: '21:10', 28: '22:39', 29: '29:29', 30: '37:24',
    }
    for q, t in p2026_3.items():
        updates.append(('2026', 'state', 'sprint', q, f'https://youtu.be/mMhTFH7RpdM?t={_sec(t)}'))

    p2025_1 = {
        1: '0:30', 2: '1:04', 3: '2:19', 4: '3:00', 5: '4:32',
        6: '5:31', 7: '5:53', 8: '7:00', 9: '8:20', 10: '9:23',
        11: '10:26', 12: '11:45', 13: '12:37', 14: '15:06', 15: '17:15',
        16: '20:59', 17: '21:54', 18: '24:00', 19: '27:34', 20: '29:25',
    }
    for q, t in p2025_1.items():
        updates.append(('2025', 'state', 'sprint', q, f'https://youtu.be/LKJaN1MpWKs?t={_sec(t)}'))

    p2025_2 = {
        21: '0:24', 22: '5:12', 23: '9:59', 24: '12:11', 25: '16:25',
        26: '21:04', 27: '24:33', 28: '28:28', 29: '32:54', 30: '37:19',
    }
    for q, t in p2025_2.items():
        updates.append(('2025', 'state', 'sprint', q, f'https://youtu.be/23u3qMPiqUI?t={_sec(t)}'))

    for q in range(1, 31):
        updates.append(('2002', 'school', 'sprint', q, 'https://youtu.be/lSmuDizdlwo'))

    return updates


def main():
    if not os.environ.get('MATHARENA_DB_PASSWORD'):
        print('Error: MATHARENA_DB_PASSWORD environment variable is not set.', file=sys.stderr)
        sys.exit(1)

    engine = db_aws.init_connection_pool()
    updates = build_updates()
    total_updated = 0

    with engine.begin() as conn:
        for year, level, fmt, q, link in updates:
            res = conn.execute(
                text(
                    "UPDATE problems SET link = :link "
                    "WHERE year = :year AND level = :level AND format = :fmt "
                    "AND question_number = :q AND (link IS NULL OR link = '')"
                ),
                {'link': link, 'year': year, 'level': level, 'fmt': fmt, 'q': q},
            )
            total_updated += res.rowcount

    with engine.connect() as conn:
        with_link = conn.execute(
            text("SELECT COUNT(*) FROM problems WHERE link IS NOT NULL AND link != ''")
        ).scalar()

    print(f'Updated {total_updated} problems. Total problems with link: {with_link}')


if __name__ == '__main__':
    main()
