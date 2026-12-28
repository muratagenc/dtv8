# b0.1 boss review (Claude, 2026-12-28 03:38) - read-only, D8-style
state: 61688d4 + d85fe42 UNREVIEWED; tests 491 OK (skipped=1) re-run 03:37
verdict-team: FAIL (haiku reviewer); impl mostly done (probe.py, config backfill, usage)
todo-by-hand (small, next session):
1 test ruling7: pause file byte-identical after dashboard + standby + doctor (missing; claimed test not in file)
2 fix runner.py:261: probing && !probe_cmd -> refuse (fail closed), not debate_cmd w/ tools
3 fix config.py:351-361 _backfill_probe_cmd: key on executable, not agent name (gap 2)
4 fix tests/test_b01_probe.py:317,:341 assertIn("", cmd) -> real check
ask-murat: probe.py:115 is_limit_error on OK replies, no length guard (pre-existing; test covers long reply)
then: boss PASS -> commit "b0.1 reviewed"
