"""One release key per target hour. UTC instants are compared across DST boundaries."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

UTC = timezone.utc
TZ = ZoneInfo('America/New_York')
# Each independent check is bound to exactly one release. A delayed check cannot
# migrate into the next slot. Only the lead checks may stage a private video.
PROBES = {'23 6 * * *': (12, True),
 '23 9 * * *': (12, True),
 '23 12 * * *': (12, False),
 '29 13 * * *': (19, True),
 '23 16 * * *': (19, True),
 '23 19 * * *': (19, False)}
HOURS = sorted({hour for hour, lead in PROBES.values()})
HISTORY = False

# One-time break. Check both the run time and the intended release time
# so a delayed run cannot backfill a skipped window after the break.
PAUSE_START = datetime(2026, 12, 26, 7, 32, tzinfo=UTC)
PAUSE_END = PAUSE_START + timedelta(hours=48)


def paused(instant):
    return PAUSE_START <= instant < PAUSE_END


def parse(stamp):
    result = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('Expected timezone')
    return result.astimezone(UTC)


def target(key):
    local = datetime.strptime(key, '%Y-%m-%d-%H').replace(tzinfo=TZ)
    if local.hour not in HOURS or local.strftime('%Y-%m-%d-%H') != key:
        raise ValueError('Invalid release key')
    return local.astimezone(UTC)


def current(instant):
    local = instant.astimezone(TZ)
    day = local.date()
    if local.hour < HOURS[0]:
        day -= timedelta(days=1)
    hour = HOURS[0] if HOURS[0] <= local.hour < HOURS[1] else HOURS[1]
    return f'{day}-{hour:02d}'


def choose(cron, created, now):
    if cron not in PROBES or created > now + timedelta(minutes=1):
        return None
    hour, lead = PROBES[cron]
    key = current(created)
    if int(key[-2:]) != hour:
        if not lead:
            return None
        day = created.astimezone(TZ).date()
        key = f'{day}-{hour:02d}'
        if target(key) <= created:
            key = f'{day + timedelta(days=1)}-{hour:02d}'
        if target(key) - created > timedelta(hours=7):
            return None
    due = target(key)
    if now >= due and current(now) != key:
        return None
    if now < due and not lead:
        return None
    return key


def delivery(privacy, now=None):
    """Called immediately before insert, after rendering and all checks."""
    now = now or datetime.now(UTC)
    if paused(now):
        raise RuntimeError('Uploads paused until ' + PAUSE_END.isoformat())
    key = os.getenv('PLANNED_RELEASE', '')
    if not key or privacy != 'public':
        return {'privacyStatus': privacy}
    due = target(key)
    if paused(due):
        raise RuntimeError('Skipped release during the pause. No YouTube request sent.')
    if now >= due:
        if current(now) != key:
            raise RuntimeError('Expired release. No YouTube request sent.')
        return {'privacyStatus': 'public'}
    if os.getenv('GITHUB_EVENT_NAME') != 'schedule' or due - now > timedelta(hours=7):
        raise RuntimeError('Early upload requires an authorized schedule')
    return {'privacyStatus': 'private', 'publishAt': due.strftime('%Y-%m-%dT%H:%M:%SZ')}


def verified(plan, actual, now=None):
    """Never treat an ordinary private upload as a confirmed scheduled release."""
    if actual.get('uploadStatus') in ('failed', 'rejected', 'deleted'):
        return False
    when = plan.get('publishAt')
    if not when:
        return actual.get('privacyStatus') == plan['privacyStatus']
    if actual.get('privacyStatus') == 'public':
        return (now or datetime.now(UTC)) >= parse(when)
    try:
        return actual.get('privacyStatus') == 'private' and parse(actual['publishAt']) == parse(when)
    except (KeyError, TypeError, AttributeError, ValueError):
        return False


def api(path):
    base = 'repos/' + os.environ['GITHUB_REPOSITORY'] + '/actions/'
    return json.loads(subprocess.check_output(['gh', 'api', base + path]))


def decide(env, now):
    if paused(now):
        return False, '', 'Production and uploads paused until ' + PAUSE_END.isoformat()
    event = env['GITHUB_EVENT_NAME']
    requested = env.get('RECOVER', '')
    if not HISTORY and event != 'schedule' and not requested:
        return event in ('push', 'workflow_dispatch'), '', 'Existing preview or manual mode'
    run = api('runs/' + env['GITHUB_RUN_ID'])
    created = parse(run['created_at'])
    if event == 'schedule':
        key = choose(env['SCHEDULE'], created, now)
    elif event == 'workflow_dispatch' and current(created) == current(now):
        key = current(now)
        if not HISTORY and (requested != key or env.get('CONFIRMED') != 'true'):
            key = None
    else:
        key = None
    if not key:
        return False, '', 'Expired or unconfirmed release'
    if paused(target(key)):
        return False, '', 'Release skipped during the pause'
    return True, key, 'Target UTC ' + target(key).isoformat()


def main():
    ok, key, reason = decide(os.environ, datetime.now(UTC))
    result = ('Continue' if ok else 'Skip') + ' ' + key + ' ' + reason
    print(result)
    with Path(os.environ['GITHUB_OUTPUT']).open('a') as out:
        print('proceed=' + str(ok).lower(), 'slot=' + key, sep='\n', file=out)
    with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a') as out:
        print(result, file=out)


if __name__ == '__main__':
    main()
