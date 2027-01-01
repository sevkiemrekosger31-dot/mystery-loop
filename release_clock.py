"""One release key per target hour. UTC instants are compared across DST boundaries."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
from zoneinfo import ZoneInfo

UTC = timezone.utc
TZ = ZoneInfo('America/New_York')
# GitHub starts these checks hours late or drops them (nine hours late on 28 December 2026).
# So no check belongs to a release any more: each one fills the first empty release from now up to LEAD ahead,
# uploaded as private with a publish time. YouTube opens it on time even when GitHub sleeps for a day.
PROBES = ('37 2 * * *', '17 5 * * *', '17 8 * * *', '17 13 * * *', '17 16 * * *', '17 19 * * *')
HOURS = [12]                # one video a day, the owner's wish of 1 January 2027
LEAD = timedelta(hours=31)
LEDGER = Path('.github/mysteryloop_uploads.json')
HISTORY = False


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
    hour = max((h for h in HOURS if h <= local.hour), default=HOURS[-1])
    return f'{day}-{hour:02d}'


def upcoming(now):
    """The release that is open now, then the ones that may already be staged, oldest first."""
    keys = [current(now)]
    day = now.astimezone(TZ).date()
    for add in range(LEAD.days + 2):
        for hour in HOURS:
            key = f'{day + timedelta(days=add)}-{hour:02d}'
            if now < target(key) <= now + LEAD:
                keys.append(key)
    return keys


def taken(key):
    """Reserved or uploaded before. A missing ledger is an error: better no video than the same one twice."""
    return key in json.loads(LEDGER.read_text(encoding='utf-8'))


def choose(cron, created, now, taken=lambda key: None):
    """First release without an upload, or None."""
    if cron not in PROBES or created > now + timedelta(minutes=1) or now - created > timedelta(hours=7):
        return None
    return next((key for key in upcoming(now) if not taken(key)), None)


def delivery(privacy, now=None):
    """Called immediately before insert, after rendering and all checks."""
    key = os.getenv('PLANNED_RELEASE', '')
    if not key or privacy != 'public':
        return {'privacyStatus': privacy}
    due = target(key)
    now = now or datetime.now(UTC)
    if now >= due:
        if current(now) != key:
            raise RuntimeError('Expired release. No YouTube request sent.')
        return {'privacyStatus': 'public'}
    if os.getenv('GITHUB_EVENT_NAME') != 'schedule' or due - now > LEAD:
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
    event = env['GITHUB_EVENT_NAME']
    requested = env.get('RECOVER', '')
    if not HISTORY and event != 'schedule' and not requested:
        return event in ('push', 'workflow_dispatch'), '', 'Existing preview or manual mode'
    run = api('runs/' + env['GITHUB_RUN_ID'])
    created = parse(run['created_at'])
    if event == 'schedule':
        key = choose(env['SCHEDULE'], created, now, taken)
        if not key:
            return False, '', 'Every release up to ' + str(LEAD) + ' ahead is ready, or this check expired'
    elif event == 'workflow_dispatch' and current(created) == current(now):
        key = current(now)
        if not HISTORY and (requested != key or env.get('CONFIRMED') != 'true'):
            key = None
    else:
        key = None
    if not key:
        return False, '', 'Expired or unconfirmed release'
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
