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

## done 2026-12-28 20:40 (Claude)
1 ruling7 test added: dashboard collect x2 + standby.paid_member_down/update_seat + doctor_main -> pause file bytes equal
2 runner.build_command: probing && !probe_cmd -> RuntimeError (fail closed)
3 _backfill_probe_cmd: template picked by executable name (same-name TEAM entry preferred), any agent name works
4 weak assertIn("",cmd) -> cmd[--tools+1]=="" (2 tests); existing doctor-view test patched wrong target (doctor.agent_ready, create=True) -> dtv8.runner.agent_ready (it ran real agy before)
5 the owner 19:58: probe reply counts as limit/auth error only in its first SHORT_REPLY(400) chars; long 401 page still counts (ruling 6 test green); new test for long healthy reply
tests: 495 OK (skipped=1). gitleaks: no leaks.
grok review: 2 tries, max-turns then 15 min timeout -> no verdict; owed next time Grok is quick.
