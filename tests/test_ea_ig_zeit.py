"""Nachbau der Zeit-Hilfen aus IG_v5_Full_EA.mq5 / IG_v6_EA.mq5 (Stand v5.01/v6.01).

Prueft die neuen Funktionen GuardDayStartSrv (Tageswechsel der Prop-Firma in Server-Zeit)
und SessOpenOf (Session einer Position nach Neustart). 1:1 aus dem MQL5-Code uebertragen.
"""
from datetime import datetime, timedelta, timezone

import pytest

TZ_NY, TZ_LON, TZ_BER = 0, 1, 2
SRV_NYCLOSE, SRV_EU, SRV_UTC = 0, 1, 2


def ts(y, m, d, hh=0, mi=0):
    return int(datetime(y, m, d, hh, mi, tzinfo=timezone.utc).timestamp())


def nth_sunday(y, m, n):
    first = datetime(y, m, 1, tzinfo=timezone.utc)
    add = (6 - first.weekday()) % 7          # weekday(): Mo=0 .. So=6
    return int((first + timedelta(days=add + 7 * (n - 1))).timestamp())


def last_sunday(y, m):
    nxt = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
    return int((nxt - timedelta(days=(nxt.weekday() + 1) % 7)).timestamp())


def us_dst(utc):
    y = datetime.fromtimestamp(utc, timezone.utc).year
    return nth_sunday(y, 3, 2) + 7 * 3600 <= utc < nth_sunday(y, 11, 1) + 6 * 3600


def eu_dst(utc):
    y = datetime.fromtimestamp(utc, timezone.utc).year
    return last_sunday(y, 3) + 3600 <= utc < last_sunday(y, 10) + 3600


def srv_offset(srv, mode):
    if mode == SRV_NYCLOSE:
        return (2 + us_dst(srv - 7200)) * 3600
    if mode == SRV_EU:
        return (1 + eu_dst(srv - 3600)) * 3600
    return 0


def to_utc(srv, mode):
    return srv - srv_offset(srv, mode)


def to_srv(utc, mode):
    return utc + srv_offset(utc + 7200, mode)


def tz_off(tz, utc):
    if tz == TZ_NY:
        return (-5 + us_dst(utc)) * 3600
    if tz == TZ_LON:
        return eu_dst(utc) * 3600
    return (1 + eu_dst(utc)) * 3600


def to_loc(utc, tz):
    return utc + tz_off(tz, utc)


def loc_to_utc(loc, tz):
    u0 = loc - tz_off(tz, loc)
    return loc - tz_off(tz, u0)


def guard_day_start_srv(srv_now, guard_tz, mode):
    loc = to_loc(to_utc(srv_now, mode), guard_tz)
    day0 = loc - loc % 86400
    return to_srv(loc_to_utc(day0, guard_tz), mode)


def sess_open_of(srv, start_min, tz, mode):
    b = srv - srv % 300
    utc = to_utc(b, mode)
    loc = to_loc(utc, tz)
    m = (loc % 86400) // 60
    m_open = (m - start_min + 1440) % 1440
    return utc - m_open * 60


def test_ftmo_tageswechsel_winter_ny_close_server():
    # Mi 2026-12-02 15:00 Server (GMT+2) = 13:00 UTC; Prag-Mitternacht = 23:00 UTC Vortag = 01:00 Server
    srv_now = ts(2026, 12, 2, 15, 0)
    assert guard_day_start_srv(srv_now, TZ_BER, SRV_NYCLOSE) == ts(2026, 12, 2, 1, 0)


def test_ftmo_tageswechsel_sommer_ny_close_server():
    # Juli: Server GMT+3, Prag GMT+2 -> Mitternacht Prag = 22:00 UTC = 01:00 Server
    assert guard_day_start_srv(ts(2026, 7, 8, 10, 0), TZ_BER, SRV_NYCLOSE) == ts(2026, 7, 8, 1, 0)


def test_tageswechsel_kurz_nach_mitternacht_server_gehoert_zum_vortag():
    # 00:30 Server (Winter) = 22:30 UTC = 23:30 Prag -> Tag hat am Vortag 01:00 Server begonnen
    assert guard_day_start_srv(ts(2026, 12, 2, 0, 30), TZ_BER, SRV_NYCLOSE) == ts(2026, 12, 1, 1, 0)


def test_tageswechsel_utc_server_berlin():
    assert guard_day_start_srv(ts(2026, 12, 2, 12, 0), TZ_BER, SRV_UTC) == ts(2026, 12, 1, 23, 0)


def test_sess_open_of_position_aus_der_laufenden_session():
    # London-Session 08:00 London. Position Mi 2026-12-02 11:17:42 Server (GMT+2) = 09:17 UTC = 09:17 London
    open_utc = sess_open_of(ts(2026, 12, 2, 11, 17) + 42, 8 * 60, TZ_LON, SRV_NYCLOSE)
    assert open_utc == ts(2026, 12, 2, 8, 0)


def test_sess_open_of_position_vom_vortag_bleibt_vortag():
    # Position vom Dienstag; nach Neustart am Mittwoch darf sie nicht der Mittwochs-Session zugeordnet werden
    tue = sess_open_of(ts(2026, 12, 1, 14, 0), 8 * 60, TZ_LON, SRV_NYCLOSE)
    wed = sess_open_of(ts(2026, 12, 2, 11, 0), 8 * 60, TZ_LON, SRV_NYCLOSE)
    assert tue == ts(2026, 12, 1, 8, 0) and wed - tue == 86400


def test_sess_open_of_us_session_sommer():
    # 09:30 New York im Juli = 13:30 UTC; Position 17:05 Server (GMT+3) = 14:05 UTC
    assert sess_open_of(ts(2026, 7, 8, 17, 5), 9 * 60 + 30, TZ_NY, SRV_NYCLOSE) == ts(2026, 7, 8, 13, 30)


@pytest.mark.parametrize("y", [2025, 2026, 2027])
def test_dst_tage(y):
    assert datetime.fromtimestamp(nth_sunday(y, 3, 2), timezone.utc).weekday() == 6
    assert datetime.fromtimestamp(last_sunday(y, 10), timezone.utc).weekday() == 6
