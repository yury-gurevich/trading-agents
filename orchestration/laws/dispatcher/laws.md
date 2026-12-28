# `Dispatcher` — Laws

**Prefix:** `DSP` · **status:** LOCKED v1.17 · **Owner:** Yury Gurevich

> Decide whether the scheduled daily graph-pull run is placed, skipped, held, or placed in degraded posture,
> brief the operator once on each run it placed, tell the operator when a container of the
> fleet fails to start, crashes or is killed, and why, stop the fleet once the night's run is
> done and start it again after its window, leave a record of what each fire did, and answer the
> operator's `/status` with the newest scheduled run's brief.

Each clause below has a stable ID (`DSP-CAT-NN`). IDs are append-only (conventions §2). A clause is
green only when a functional test cites its ID (conventions §3). Tests + status live in
`test-plan.md`.

## Identity & purpose (`IDN`)

- **DSP-IDN-01** — The scheduled dispatcher decides one outcome for a scheduled NYSE session:
  place the day-keyed `RunRequest`, skip with an explicit reason, hold because fleet readiness is not
  acceptable, or place a degraded run under the pack-declared exception. It does not sequence the
  downstream trading stages.
- **DSP-IDN-02** — The scheduled dispatcher owns `RunHold` placement decisions and scheduled
  `RunRequest` placement for its own run ids. It reads master-owned `FleetPreflight` facts and never
  owns or rewrites them.
- **DSP-IDN-03** — `orchestration.dispatcher.Dispatcher` is outside this book: it is the older
  event-driven wrapper that publishes `run.trigger` once invoked and records the final snapshot. This
  book governs `scheduled_dispatch*.py`, readiness gating, hold answers, notices, the daily brief
  (`orchestration/daily_brief*.py`, `DSP-IDN-04`), the container sensor
  (`orchestration/container_*.py`, `DSP-IDN-05`), each fire's record
  (`orchestration/dispatch_fire.py`, `DSP-OBS-05`), the fleet's sleep (`orchestration/fleet_*.py`,
  `DSP-IDN-07`) and the status reader (`orchestration/status_*.py`, `scripts/answer_status.py`,
  `DSP-IDN-06`). *(DRIFT-077.)*
- **DSP-IDN-04** — The scheduled dispatcher sends one daily brief per scheduled run it placed
  (`orchestration/daily_brief*.py`): a plain-text report to the operator of what the run did. It
  reports and never decides: no brief changes a placement, a hold, a notice, or any fact another
  component owns.
- **DSP-IDN-05** — The scheduled dispatcher runs the container sensor (`orchestration/container_*.py`,
  DL-301): on each fire it reads the platform's container events from the log workspace, records the
  ones it keeps and tells the operator of each alarm once, and of a crash loop the master has already
  escalated once a run (`DSP-IDM-06`). It reports and never decides: no sensor read
  changes a placement, a hold, a notice, the brief's other lines, or any container.
- **DSP-IDN-06** — The status reader answers the operator's `/status` (`orchestration/status_*.py`,
  `scripts/answer_status.py`, DL-336): one fire reads the operator's bot once and answers each new
  ask with the newest scheduled run's brief as it reads at that moment. It reports and never
  decides: no reply changes a placement, a hold, an answer, a notice, or any fact another
  component owns. What starts its fires is outside this version.
- **DSP-IDN-07** — The scheduled dispatcher puts the fleet to sleep (`orchestration/fleet_*.py`,
  DL-338): once the night's run is done it stops the fleet's container apps, and after the
  window it starts them again, so no app idles from the run's end to the window's end and none
  is left stopped into the day. It decides nothing about a run: no stop or start changes a
  placement, a hold, a notice, the brief, the sensor or any fact another component owns.

## Inputs (`IN`)

- **DSP-IN-01** — Scheduling input is an `as_of` date within the known NYSE calendar. A date beyond
  the calendar raises an explicit `CalendarWindowExceededError`; a non-session date skips before
  readiness or human-answer handling.
- **DSP-IN-02** — Placement requires a non-empty configured universe. An empty universe is an error
  for both normal placement and human `run_now` override placement.
- **DSP-IN-03** — Fleet readiness input is the latest parseable `FleetPreflight` within
  `preflight_max_age_minutes`. Missing, stale, malformed, or non-degradable failed evidence holds the
  run. A failed check degrades only when every failure belongs to a pack-declared degradable agent.
- **DSP-IN-04** — Human answers are only `run_now` or `skip_today`, scoped to the matching scheduled
  `run_id`. Free text, stale run ids, and malformed answer payloads cannot decide today's placement.
- **DSP-IN-05** — The sensor's input is the rows of the workspace's `ContainerAppSystemLogs_CL` that
  reached it inside the read window, read by their ingestion time, and for an alarm's why the stderr
  lines of `ContainerAppConsoleLogs_CL` of the same replica, or, for a failure of the platform itself,
  the row's own reason and message. A row is an alarm (a failed start or a failed scale-up, a revision
  that failed to provision, a scale rule the scaler refused, a memory kill, an exit with code 137, any
  other exit whose code is not 0 or cannot be read, a revision update the platform failed, the
  platform's autoscaler failing to read or update a scale unless it found the revision gone, any
  other row the platform marks `error`, and any other row it marks `Warning` except the five each
  deploy and each wake leave behind: a replica waiting for its node, a probe refused while a replica
  starts or stops, a scale object checked or removed with its revision, and a completed container),
  a report (a preemption, or a node scale-down that moved a replica), or
  nothing; an exit with code 0 is nothing. The app is the row's app or job name, else its revision's
  name less the revision suffix, else `unknown`.
- **DSP-IN-06** — A status fire's input is the bot's queued updates, read once and without an
  offset. An ask is a message from a private chat whose id is the configured operator chat, whose
  text is `/status` alone, in any case, with or without `@` and a bot's name. Any other text from
  that chat is other text. Every other update (another chat, a group, a button press, a shape it
  cannot read) is ignored.

## Triggers (`TRG`)

- **DSP-TRG-01** — A cron fire may place a run only inside the action window, read by the fire's
  ten-minute tick (the job's cron is `*/10`, and a fire lands seconds after its tick): from
  `_ACTION_START=22:30 UTC` to the last placing fire, `_ACT_BY=23:10 UTC`. The last placing fire leaves
  a run 20 minutes before the fleet's window ends at 23:30 UTC, which the longest measured run fits
  (DL-309). A late `run_now` answer remains evidence but cannot place a run.
- **DSP-TRG-02** — Calendar skip is evaluated before readiness, Telegram polling, notices, or hold
  writes.
- **DSP-TRG-03** — Every fire whose `as_of` is its own UTC date attempts that day's brief after the
  calendar skip and before the action-window return, so fires after `_ACT_BY` attempt it too; a fire
  for a past session briefs nothing. It sends once the run's `Snapshot` exists. On the day's last fire
  (`LAST_FIRE=23:50 UTC`, the cron's last tick) a placed run with no `Snapshot` gets one RED brief
  instead. A skipped run, or a held run with no `RunRequest`, gets no brief.
- **DSP-TRG-04** — Every fire runs the sensor once, after its dispatch, whatever the dispatch's
  outcome: placed, skipped, held, or failed. With no `LOG_ANALYTICS_WORKSPACE_ID` in the job's
  environment the sensor does nothing and the fire's output is unchanged. A read ends at the fire's
  time and starts `container_sensor_overlap_minutes` before the previous successful read ended; the
  first read starts `container_sensor_first_read_hours` back, and no read starts further back than
  `container_sensor_max_lookback_hours`.
- **DSP-TRG-05** — A fire that leaves its run held with no answer recorded stays on the operator's
  bot until 30 seconds before the next ten-minute tick (DL-332), in long polls of at most 25 seconds
  that confirm nothing, and at most four polls for each one the time allows. On a press it records,
  acknowledges and confirms the answer at once and, while the time is at or before `_ACT_BY`, acts on
  it in the same fire (`DSP-TRG-01`); after `_ACT_BY` it records only. It stops at the run's first
  effective answer, at that deadline, or at a wait that fails, which becomes a `telegram` `Fault`
  (`DSP-STA-02`). An update that is not an answer is confirmed after the wait that returned it. A
  fire that placed or skipped the run, or found it answered, does not listen. Telegram drops a press
  nobody reads in about 2.5 to 4 minutes and refuses an acknowledgement about 15 seconds after the
  press (DL-331), so a fire that polled once heard most presses too late or not at all.
- **DSP-TRG-06** — A status fire makes no call to the bot while the scheduled run of its own UTC
  date is held with no effective answer and the time is 22:00 to 23:59 UTC, the hours a dispatcher
  fire can listen (`DSP-TRG-05`): a second reader of the bot ends one of the two with 409, and a
  status read confirms past a press. Such a fire prints that it skipped.
- **DSP-TRG-07** — Status fires are the Container Apps job `status-cron` on the dispatcher's image,
  running `python scripts/answer_status.py` on the cron `2-59/5 * * * *` UTC, the deploy script's
  `$STATUS_CRON`: every five minutes, all day, two minutes off the dispatcher's ten-minute ticks (the
  operator, 2026-12-04, DL-337). One replica a fire, no retry, and at most 240 seconds, so a fire has
  ended before the next one starts and two status fires never read the bot at once.
- **DSP-TRG-08** — Every fire whose `as_of` is its own UTC date, which did not listen
  (`DSP-TRG-05`), and whose job holds `FLEET_SLEEP_SCOPE`, `FLEET_SLEEP_APPS` and `POSTGRES_DSN`,
  runs the fleet's sleep once, after its dispatch and before its record (`DSP-OBS-05`); any other
  fire makes no call and its output is unchanged. The day is done when it is not a session, or
  when its run's chain reaches its `Snapshot`. A fire whose ten-minute tick is from 22:00 to
  before 23:30 UTC (`WINDOW_START`, `WINDOW_END`: the deploy script's `$MasterScaleStart` and
  `$ScaleEnd`) on a done day stops each listed app whose running status is `Running`, the master
  last; every other fire starts each one whose status is `Stopped`, the master first. A stopped app
  ignores its wake window (DL-219), so the 23:30 fire and those after it start the night's
  stopped apps again; a start outside the window gives an app one replica for about six minutes
  (measured 2026-12-05). An app in any other status, or one that answers 409, is left for the
  next fire.

## Outputs (`OUT`)

- **DSP-OUT-01** — Successful normal placement writes exactly one day-keyed `RunRequest`
  (`run-request:sched-YYYY-MM-DD`) with the selected tickers and no degraded-posture properties.
- **DSP-OUT-02** — A skipped run returns a stated reason and writes no `RunRequest` or `RunHold`.
- **DSP-OUT-03** — A readiness hold writes one active `RunHold` with run id, as-of date,
  readiness state, preflight key, and failures; repeated failing fires reuse the active hold.
- **DSP-OUT-04** — A degraded placement writes `run_posture="degraded"`, `degraded_by` and `buys_held`
  on the `RunRequest`, releases any active hold, and leaves normal placements byte-compatible.
  `buys_held` is `false` only when the pack's posture table declares `holds_buys` `false` for every
  failed agent; an agent the table does not list, or whose row does not say, holds the buys.
- **DSP-OUT-05** — A newly held run sends one operator notice with exactly the two legal answer
  buttons. Its text names the failed checks, the act-by time, and that an answer after it is
  recorded but starts no run; it promises no answer cadence (DL-333). A degraded placement sends
  one informational notice and no answer buttons, and it says what the `RunRequest` records: that
  the run places no new buys, or that buys, exits and stops run as usual.
- **DSP-OUT-06** — A brief is plain text, with the fire's time in the operator's zone (UTC only
  without zone data). It carries the pack's acceptance verdict (`accept_run`) and a `degraded` mark
  for a degraded run; the equity the run's `Snapshot` stored and its change since the previous
  scheduled run with a `Snapshot` (by `PMRun.created_at`), or that there is no figure; the benchmark
  clause of the `Snapshot`'s `headline_summary`; the orders the run placed; the fills that became
  known (`broker_status_refreshed_at`) since that previous run, a resting stop's fill read as stopped
  out; and the open incidents and critical flags the supervisor's health derives. Every figure is read
  as stored, never recomputed. A RED brief says the run did not finish, names the last stage that
  finished, and carries the run's orders and the same needs-you counts.
- **DSP-OUT-07** — A sensor read writes one `ContainerEvent` for each new row it keeps (app, revision,
  replica, kind, whether it is an alarm, the platform's reason and message, the exit code when there is
  one, the repeat count, when it happened, the why line for an alarm, the read that found it) and one
  `ContainerSensorRead` (its window; the rows it read; what it recorded, its alarms and reports; how
  many it told, and its message id or why the message was not sent; whether the look-back cap or the
  row limit cut it). When alarms are untold it sends one plain-text message for all of them, one line
  per kind of failure (a kind and an exit code, or the one cause `DSP-IDM-06` names) across apps
  (DL-301 D5): first how many apps and how
  many kinds; then each kind, newest first, with its apps (four named, the rest counted), its repeat
  count when above one (each replica's highest count, summed), its latest time in the operator's zone
  with UTC beside it (UTC alone when the zone cannot be read), and under it the why line of its latest
  alarm that has one, naming that alarm's app; at most `container_sensor_alarm_groups_max` kinds, the
  remaining kinds counted; and a note when the cap cut the read.
- **DSP-OUT-08** — From the sensor's first read on, every brief carries one container line before
  needs-you: that the sensor's latest read failed and why; or that it has not read in 24 hours; or that
  it recorded no alarm in 24 hours; or how many alarms it recorded in 24 hours, repeats counted as in
  `DSP-OUT-07`, naming at most three kinds of failure with their apps and counting the rest; a refused
  app's alarms are one kind, under their cause (`DSP-IDM-06`). Before the
  first read the brief carries no such line.
- **DSP-OUT-09** — A brief whose last 24 hours hold an `AgentInstance` activated on an LLM candidate
  with another passed over, or whose run's `DeliberationRun` names an `llm_switches` line, carries
  one line after the container line and before needs-you: `LLM: ` then, for each distinct choice and
  passed-over list, the agent types sorted, ` on ` the chosen `vendor/model/effort`, and in brackets
  `passed over ` each passed-over line; then each `llm_switches` line followed by ` during the run`;
  the parts joined by ` · `. With neither there is no line.
- **DSP-OUT-10** — A finished brief whose book holds a name carries the book's lines after the
  fills and before the container line (DL-311). The book is the active `Position` lots, summed by
  ticker (the quantity, and the cost as quantity × `opened_price_cents`), each joined to its held
  claim for the run's session, read by key (`barrier-garch-v1:held:{ticker}:{session}`, the session
  being the `RunRequest`'s `requested_at`), never by listing the claims; a claim lacking a figure the
  lines need, or holding one that is not a number, is no claim. With no claim for the session the
  brief carries one line, `Book: N held · no forecast for <session>`. Otherwise two. The first is
  `Book: N held · ` then, over the claims whose `target_basis` is `rebased` (the close at or past the
  declared target): how many, their gain now (quantity × close − cost), the part of it above the
  target (quantity × (close − `target_price`)) and their gain at their stops (the gain less quantity
  × (close − `stop_price`)); or `none past its target`. The second is `Odds, next H sessions, M names
  (not yet scored): ` then the sums of the claims' `p_target_first`, `p_stop_first` and `p_neither`
  to one decimal; then the names whose `p_stop_first` exceeds their `p_target_first`, likeliest
  first and ties by ticker, three named with their chance in whole percent and the rest counted;
  then the held names with no claim, four named and the rest counted. Prices are cents rounded from
  the claim's dollars, and every figure is a stored one or a sum of them. A RED brief carries no
  book line.
- **DSP-OUT-11** — A status fire with new asks sends one plain-text reply through the injected port
  to the configured operator chat, never to a chat an update names (DL-336): `Status: the latest
  scheduled run, ` and its run id, then `briefed ` and the brief's time in the operator's zone or
  `not briefed yet`; then that run's brief as composed at the fire's time (`DSP-OUT-06` to
  `DSP-OUT-10`). The newest scheduled run is the `run-request:sched-YYYY-MM-DD` with the latest
  date on or before the fire's UTC date. With none the reply is `Status: no scheduled run yet.`; a
  brief that cannot be composed is named by its field, never a value. Other text gets one help
  line a fire: `I answer /status only: the latest scheduled run's brief, as it reads now.`

## Prohibitions (`NEV`)

- **DSP-NEV-01** — The scheduled dispatcher never writes master-owned `FleetPreflight` evidence.
- **DSP-NEV-02** — The scheduled dispatcher never talks to the broker, never chooses tickers beyond
  the configured universe membership, and never decides what to buy, sell, size, or veto.
- **DSP-NEV-03** — The sensor never acts on a container: it starts, stops, scales, restarts and
  reconfigures nothing, and calls no management API. It reads the log workspace and tells.
- **DSP-NEV-04** — The scheduled dispatcher never holds a run whose day-keyed `RunRequest` exists.
  Once an earlier fire placed it, on a passing check or on a `run_now` answer, a fire reads no
  readiness, writes no `RunHold` and sends no hold notice; it reports `already-placed`, and inside
  the action window it retries a degraded notice that was not sent.
- **DSP-NEV-05** — The status reader never answers, records or prints anything of an ignored
  update, never records a hold answer or acts on a press, never prints or stores an update's
  text, and writes only `StatusRequest` and `Fault`.
- **DSP-NEV-06** — The fleet's sleep never stops an app before the day's run has its `Snapshot`
  on a session day, never stops one at a tick outside 22:00 to before 23:30 UTC, never stops or
  starts an app its job's list does not name, and never changes an app's image, configuration,
  scale rules or replicas: it reads the running status and calls stop or start, nothing else.
  A day it cannot read (no graph, a calendar that fails) is not done.

## State & effects (`STA`)

- **DSP-STA-01** — `RunHold` facts are append-only: recovery adds `released_at`, and a later re-hold
  creates a new key rather than mutating a released hold into active evidence.
- **DSP-STA-02** — Telegram send, poll, wait, ack, and confirm failures are contained as graph faults and
  do not crash scheduled dispatch.

## Determinism & idempotency (`IDM`)

- **DSP-IDM-01** — The scheduled run id is deterministic from the session date:
  `sched-YYYY-MM-DD`.
- **DSP-IDM-02** — Re-firing the same scheduled placement is idempotent: once the day's `RunRequest`
  exists a fire writes no `RunRequest` and no `RunHold`, and until it exists failing runs merge to
  one active `RunHold`.
- **DSP-IDM-03** — At most one brief per run id. A fire sends only while the run's `RunRequest`
  carries no `brief_sent_at`; a successful send writes `brief_sent_at`, `brief_message_id`, and
  `brief_verdict` (the verdict the brief carried, `NOT_FINISHED` for a RED brief) on that
  `RunRequest`. A failed send writes nothing, so a later fire retries.
- **DSP-IDM-04** — A row read twice is recorded once: a `ContainerEvent`'s key is a digest of the row's
  own fields. Each alarm is told by one message: a sent message adds a `TOLD` edge from its
  `ContainerSensorRead` to every alarm it told. An alarm whose message was not sent stays untold and
  is told by a later fire's message, while it was recorded less than
  `container_sensor_max_lookback_hours` before that fire. A repeat of a refusal already told gets its
  `TOLD` edge from the read that told it (`DSP-IDM-06`); that read's `told` stays the number its own
  message carried.
- **DSP-IDM-05** — Each ask is answered once. A sent reply writes one `StatusRequest`
  (`status-request:` and the update id) for each new ask it answered, and an ask whose record
  exists is not answered again. A fire confirms past the newest update it read only once its
  reply and help line were sent; a reply or help line not sent leaves the queue unconfirmed, so a
  later fire answers it.
- **DSP-IDM-06** — A crash loop whose cause the master has escalated is told once a run (DL-347). An
  alarm is a refusal's when all of these hold: its app has an `Escalation` that names failed
  credentials and is not resolved (its `agent_type`, `_` read as `-`), written at or at most ten
  minutes before the alarm happened; it is what a refused start leaves (the platform's `Persistent
  Failure to start container`, an exit with code 1, or a revision that failed to provision); and its
  why line is empty or carries the master's answer, `HTTP Error 422`. Such alarms are one kind of
  failure, `stopped by a refused ` and the credentials of the latest such `Escalation` and
  ` credential`, and its why says that the master has escalated it and that its restarts are not told
  again this run. Once a message of a fire told that app's refusal, every later alarm of the same app
  and the same credentials that a fire of the same UTC date (one run's fires share one) reads joins
  it and is not sent. Every other alarm is told at once as before: the same app's of another kind,
  exit code or why line, another app's, other credentials', and the first of the next date. No alarm
  is dropped: each is recorded, each is counted in the brief (`DSP-OUT-08`), and a refusal whose
  message was not sent stays untold (`DSP-IDM-04`).

## Ordering & concurrency (`ORD`)

- **DSP-ORD-01** — The latest valid `FleetPreflight` wins. Older failures, malformed timestamps, and
  non-string timestamps cannot displace a fresher valid check.
- **DSP-ORD-02** — The first effective answer for a run decides placement. Later answer facts remain
  visible but cannot reverse the first decision; replayed Telegram updates do not duplicate evidence.

## Failure, recovery & rollback (`FAIL`)

- **DSP-FAIL-01** — Telegram-port exceptions or reported protocol errors become durable faults and
  caller-selected fallbacks. A fault names the call's first failure, and no later step's word
  replaces it: a refusal Telegram explains (an HTTP error whose body is its JSON answer with `ok`
  false) is one word, `telegram_`, the error code and the description lowercased with every other
  run of characters made `_`, cut to 80 characters (`telegram_403_forbidden_bot_was_blocked_by_the_user`);
  a transport exception is its type; any other answer is `telegram_response_invalid`; and
  `telegram_message_id_missing` is only a send Telegram accepted without a message id (DL-333). The
  word carries no request text, token or URL.
- **DSP-FAIL-02** — An empty configured universe fails loudly rather than placing an empty
  `RunRequest`.
- **DSP-FAIL-03** — Composing or sending a brief can fail only into a fault: an exception, a send the
  port reports failed, or a brief module the image lacks becomes one `Fault`, and the fire goes on. A
  brief never changes the placement outcome and never crashes the fire.
- **DSP-FAIL-04** — The sensor can fail only into its own records and its own line. Once the graph is
  open, a workspace read that fails, a missing managed identity, a sensor module the image lacks (the
  script imports only `container_sensor_guard`), or a graph write that fails becomes one `Fault` and a
  failed `ContainerSensorRead`; a graph that refuses even those gets an error line on stderr. A
  message the port reports unsent is a `Fault` too. Before the graph is open (no `POSTGRES_DSN`, or
  settings, a reader or a graph that cannot be built) the sensor prints one error line and records
  nothing. The fire's placement and its exit code are never changed by the sensor, and a failed read
  does not move the next read's start.
- **DSP-FAIL-05** — A fire's record can fail only into a `Fault` and one line. A graph that cannot
  be built for it prints `error fire record not written: ` and the error's type; a write the graph
  refuses becomes one `Fault` (capability `dispatch_fire`) and the same line; a `Fault` the graph
  refuses too leaves the line alone, and a graph that fails to close adds one `error fire record
  close: ` line. The fire's printed lines, its exit code and the sensor after it are unchanged
  (DL-334).
- **DSP-FAIL-06** — A status fire fails only into a `status` `Fault` and its line. A read, a send,
  a help line or a confirm that the port refuses or that raises is one `Fault` (capability
  `status`) naming the port's error word or the exception's type, never a message; a read, reply or
  help line not sent ends the fire with an error line, and the entrypoint exits 1; a refused confirm
  leaves the reply and its record standing. A missing `POSTGRES_DSN`, `TELEGRAM_BOT_TOKEN` or
  `TELEGRAM_CHAT_ID`, or a chat id that is not a number, is one error line and exit 1 before any
  call; a graph that fails is named by its type.
- **DSP-FAIL-07** — The fleet's sleep fails only into its counts, its line and one `Fault`. Every
  listed app is tried whatever another did. A status read refused with any code, a stop or start
  refused with any code but 409, a transport failure, a reply of the wrong shape, a missing
  identity or token, or an app name or scope outside the platform's rule counts the app failed and
  keeps the first failure's word (the status code, `transport`, `shape`, `no-identity`,
  `no-token`, `app-name`, `scope`, or an exception's type); a 409 to a stop or start, or an app
  between states, is busy, not failed. A fire with a failure writes one `Fault` (capability
  `fleet_sleep`) naming the verb, the count and the word, never a URL, a body or a token, and
  prints its line on stderr. The fire's placement, its other lines, its exit code, its record and
  the sensor after it are unchanged.

## Type alignment (`TYP`)

- **DSP-TYP-01** — `ScheduledDispatchResult` is the dispatcher output contract and its action space
  is exactly `placed`, `already-placed`, `skipped`, or `held`, with readiness details present only
  when relevant.

## Security & privilege (`SEC`)

- **DSP-SEC-01** — Telegram credentials are held by the injected Telegram port; scheduled-dispatch
  logic receives only the port interface and never logs or returns raw credentials.
- **DSP-SEC-02** — P&L amounts leave the dispatcher only in the daily brief and the status reply
  (`DSP-OUT-11`), only to the configured operator chat, and only through the injected Telegram
  port (DL-230, DL-336). The job's printed output and
  every fault carry no amount: a brief's fault names its step and an error type, never a value.
- **DSP-SEC-03** — The sensor reads as the job's system-assigned managed identity, which holds the role
  Log Analytics Reader on the one log workspace and, for the fleet's sleep, the one role of
  `DSP-SEC-05`, and nothing else; no credential for it is stored
  anywhere. A console line leaves only with credentials in a URL, named secrets, bearer tokens, runs of
  32 or more token characters and amounts masked, and cut to 160 characters. A printed line, a fault
  and a read record name a failure by its error type and a status word, never a reply body, a query or
  a token. Only a replica name that matches the platform's naming rule is put into a query.
- **DSP-SEC-04** — The status job holds the dispatcher's graph credential and the operator's bot and
  nothing else: no Service Bus connection, no managed identity, no workspace id (DL-337). It
  connects as the dispatcher's Postgres role, so the role flip that moves the dispatcher job's
  credential moves the status job's in the same step.
- **DSP-SEC-05** — The fleet's sleep calls Azure Resource Manager as the dispatcher job's
  system-assigned identity, which holds the custom role `trading-agents-fleet-sleep` on the fleet's
  resource group: `Microsoft.App/containerApps/read`, `.../start/action` and `.../stop/action`, and
  no other action. No credential is stored. It makes three calls only, a GET of one app, and a POST
  to its `stop` or `start`, at API version `2024-03-01`, each labelled `application/json` (unlabelled,
  urllib calls the POST's empty body a form and ARM refuses it 415); an app name is put into a URL only when it
  matches the platform's naming rule, and the scope only when it is one resource group in full.

## Dependencies (`DEP`)

- **DSP-DEP-01** — The scheduled dispatcher depends on the graph store (`DEP-POSTGRES`), UTC clock
  (`DEP-CLOCK`), provider-owned market calendar, configured universe source, and Telegram port for
  optional operator notices, answers, and the daily brief. For the brief its graph reads include the
  run's chain to its `Snapshot`, `Fill`, `Fault` and `Flag` facts with their resolutions, the
  master's `AgentInstance` records of the last 24 hours, the active `Position` lots and the
  forecaster's held `BarrierForecast` claims for the run's session, and the pack's acceptance
  verdict. The sensor depends on the job's managed-identity endpoint, the log
  workspace's query API and the master's `Escalation` records, which the brief's container line reads
  too. The fleet's sleep depends on the job's managed-identity endpoint, Azure
  Resource Manager and the run's chain to its `Snapshot`. The status reader depends on the graph
  store, the UTC clock and the operator's bot through the injected port.
- **DSP-DEP-02** — Every deploy path that makes or changes the dispatcher job keeps the status job
  (`infra/deploy-agents.ps1`, DL-337): a full `up` creates or updates it after the dispatcher job,
  reading its state back from the job; `vocabulary` sets its graph vocabulary and fails if that
  fails; `postgres-flip` sets its credential; the env guard refuses an `up` that would drop a key set
  on it by hand, and reads a target that does not exist yet as holding no keys; `down` deletes it.
  The action `status-job` creates or updates it alone, without a full `up`.
- **DSP-DEP-03** — Every full `up` keeps the fleet's sleep after the sensor step (DL-338): it
  assigns the job its identity, creates the role with exactly its three actions when it is
  absent, reads the role back and assigns it on the resource group only when the actions are
  exactly those, and sets `FLEET_SLEEP_SCOPE` (the group) and `FLEET_SLEEP_APPS` (the master and
  every app of `$AGENTS`) on the job; the env guard plans both names. The action `fleet-sleep` does
  this alone and fails when any read-back does.

## Observability & audit (`OBS`)

- **DSP-OBS-01** — Holds, releases, answers, notices, degraded-posture causes, and Telegram faults are
  reconstructable from graph facts and returned dispatcher results.
- **DSP-OBS-02** — Human notice deadlines name the operator's Melbourne time first and include the
  UTC deadline as a fallback.
- **DSP-OBS-03** — Each sensor run prints one line: the rows read, the new events, the alarms, how
  many were told and, when there are any, how many were of a refusal already told, or the failure.
  Every alarm and report the sensor kept, and every read, is
  reconstructable from `ContainerEvent` and `ContainerSensorRead` facts and their `TOLD` edges.
- **DSP-OBS-04** — Each fire prints one line that names what it did and why: `placed` with the
  calendar's reason on the fire that wrote the run; `already-placed` on every later fire; `held`
  with the readiness state and the failure count, or, once the action window has passed, that it
  has; `skipped` with the calendar's reason, `operator` for a skip answer, or which side of the
  action window the fire is on, with the window's times. A fire that listens (`DSP-TRG-05`)
  prints a second line: how long it listened and what came of it.
- **DSP-OBS-05** — Every fire leaves one `DispatchFire` record of what it did (DL-334), written
  after its dispatch and any listening and before the sensor (`DSP-TRG-04`), whatever the outcome.
  Its key is `dispatch-fire:` and the fire's start in UTC to the second. It holds the run id, the
  `as_of` date, the fire's ten-minute tick, its start and end in UTC, its action (`placed`,
  `already-placed`, `skipped` or `held`, as its line says, or `failed` for a fire that ended with
  exit code 1), the reason its line prints (for `failed`, `calendar-window-exceeded` or the
  exception's type, never its message), the failure count and the exit code; a fire that listened
  adds how long, what came of it and, when an answer was acted on, the action it led to; a fire
  whose fleet's sleep made calls adds what `DSP-OBS-07` names. A fire
  with no `POSTGRES_DSN` records nothing. The record holds words and counts, never an amount
  (`DSP-SEC-02`).
- **DSP-OBS-06** — Each status fire prints one line: that it skipped (`DSP-TRG-06`); or `status
  read N updates: ` then the asks answered, those already answered, the other text and the ignored
  updates; or an error line. A `StatusRequest` holds the update id, the message's own Unix time,
  when it was answered, the run id (empty before the first run), the outcome (`answered`,
  `no-run` or `compose-failed`) and the reply's message id; never the asker's text.
- **DSP-OBS-07** — A fire whose fleet's sleep made calls prints one line after its dispatch's:
  `fleet stop: ` or `fleet start: `, then how many apps it stopped or started, how many were
  already so, busy and failed; a fire with a failure prints it as `error ` and the line, closed by
  the first failure's word in brackets. Its `DispatchFire` adds `fleet_action`, `fleet_changed`,
  `fleet_busy`, `fleet_failed` and, after a failure, `fleet_error`. A fire that made no call prints
  and records nothing of the fleet.

## Performance envelope (`PERF`)

- **DSP-PERF-01** — Human override placement is bounded to the 22:30-23:10 UTC action window; outside
  that window the dispatcher does not begin a run.
- **DSP-PERF-02** — While a fire listens, a press is acknowledged within seconds of reaching the
  bot, inside Telegram's limit of about 15 seconds, and a `run_now` pressed at or before `_ACT_BY`
  starts the run in that fire, not at the next tick.

## Capability declaration (`CAP`)

```json
{
  "graph": {
    "operations": ["read", "append_write"],
    "labels_owned": [
      "RunHold", "ContainerEvent", "ContainerSensorRead", "DispatchFire", "StatusRequest"
    ],
    "labels_written": [
      "RunRequest", "RunHold", "RunHoldAnswer", "Fault", "ContainerEvent", "ContainerSensorRead",
      "DispatchFire", "StatusRequest"
    ],
    "labels_read": [
      "FleetPreflight", "RunRequest", "RunHold", "RunHoldAnswer", "MarketData", "ScanRun",
      "AnalystRun", "PMRun", "DeliberationRun", "OrderIntent", "ExecutionRun", "MonitorRun",
      "Snapshot", "Fill", "Fault", "FaultResolution", "Flag", "FlagResolution",
      "BrokerPositionSnapshot", "ContainerEvent", "ContainerSensorRead", "AgentInstance",
      "Position", "BarrierForecast", "StatusRequest", "Escalation"
    ],
    "access": "bounded dispatcher placement; the brief marks only its own RunRequest"
  },
  "log_workspace": {
    "operations": ["query"],
    "access": "managed identity; Log Analytics Reader on one workspace"
  },
  "container_apps": {
    "operations": ["read_running_status", "stop", "start"],
    "access": "managed identity; trading-agents-fleet-sleep on the fleet's resource group"
  },
  "calendar": {
    "operations": ["read_session_status"],
    "source": "provider-owned NYSE calendar"
  },
  "telegram": {
    "operations": [
      "send_notice", "poll_answer", "wait_answer", "ack_answer", "confirm_offset", "send_brief",
      "send_alarm", "read_updates", "send_status"
    ],
    "access": "injected port"
  }
}
```

## Parameters (`PARAM`)

| Name | Value | Type | Tunable | Rationale |
| --- | --- | --- | --- | --- |
| `operator_timezone` | `"Australia/Melbourne"` | `str` | YES | The operator reads their own local 24-hour time, never UTC. |
| `universe` | `"sp500"` | `str` | YES | Paper-stage default scan universe when a trigger does not specify one. |
| `provider_max_staleness_days` | `7` | `int >= 0 <= 30` | YES | Daily dispatcher accepts a one-week fixture window across weekends. |
| `pm_starting_cash` | `Decimal("100000.00")` | `Decimal >= 0 <= 1000000000` | YES | Seed paper PM sizing with a deterministic portfolio value. |
| `preflight_max_age_minutes` | `70` | `int >= 10 <= 240` | YES | Require the latest hourly fleet preflight with ten minutes of scheduling slack before placing a trading run. |
| `container_sensor_first_read_hours` | `24` | `int >= 1 <= 168` | YES | The first read covers one day: the day's deploys are seen, and a month of old events does not arrive as one alarm. |
| `container_sensor_max_lookback_hours` | `168` | `int >= 24 <= 720` | YES | A read after a long gap covers at most a week of the workspace's 30 days. |
| `container_sensor_overlap_minutes` | `10` | `int >= 3 <= 60` | YES | An event reached the workspace up to 2 min 36 s late (measured 2026-10-14); a row read twice is recorded once. |
| `container_sensor_alarm_groups_max` | `8` | `int >= 1 <= 20` | YES | One alarm message stays readable and inside Telegram's limit; the rest are counted. |
| `container_sensor_timeout_seconds` | `20.0` | `float >= 1.0 <= 120.0` | YES | A slow workspace read cannot hold the fire. |

## Divergence register

| ID | Law says | PRD / mission / code says | Decision needed |
| --- | --- | --- | --- |
| — | No S229 dispatcher divergence found. | The served-path `orchestration.dispatcher.Dispatcher` is named out of scope by DL-221, not contradicted by this book. | Not applicable. |

## Changelog

- v1 — S229 authored dispatcher scheduled-placement and human-hold law book; closed DRIFT-068 and
  DRIFT-069 by declaring the readiness/degraded and notice/answer guarantees.
- v1.1 — S234 (E19.1, DL-230, DL-231): the daily brief. New `DSP-IDN-04`, `DSP-TRG-03`,
  `DSP-OUT-06`, `DSP-IDM-03`, `DSP-SEC-02` (the operator's DL-230 decision that amounts may leave,
  and only here), and `DSP-FAIL-03`; `DSP-DEP-01` and `CAP` amended for the brief's reads, its
  `send_brief` port operation, and `labels_read`. The reporter's security clause is unchanged: the
  reporter still sends nothing (DL-230). This book names no other book's clause IDs, because the
  coverage gate reads every clause-shaped ID in it as this book's own. `DSP-IDN-03`'s scope sentence
  and the purpose line predate the brief (DRIFT-077). `DSP-SEC-01` is now proven across every port
  operation.
- v1.2 — S251 (DL-259, DL-260; DRIFT-077): the purpose line and `DSP-IDN-03`'s scope sentence name the
  daily brief, which `DSP-IDN-04` added in v1.1 without touching either. `DSP-IDN-03` stays ⬜. No
  behaviour change; 32 / 36 unchanged.
- v1.3 — S275 (DL-301, work-queue 119): the container sensor. New `DSP-IDN-05`, `DSP-IN-05`,
  `DSP-TRG-04`, `DSP-OUT-07`, `DSP-OUT-08`, `DSP-NEV-03`, `DSP-IDM-04`, `DSP-FAIL-04`, `DSP-SEC-03` and
  `DSP-OBS-03`; the purpose line, `DSP-IDN-03`'s scope sentence, `DSP-DEP-01`, `CAP` and `PARAM`
  amended for it.
- v1.4 — S276 (DL-289, work-queue 123): the brief's LLM line. New `DSP-OUT-09`; `DSP-DEP-01` and
  `CAP` amended for the `AgentInstance` read.
- v1.5 — S277 (DL-289 P3, work-queue 123): the brief's LLM line also names a switch during the run,
  read from the run's `DeliberationRun`. `DSP-OUT-09` amended. No clause added.
- v1.6 — S278 (DL-301 amendment 7, work-queue 133): a failure the platform logs is an alarm
  whoever caused it: a revision update the platform failed, its autoscaler failing, and any other
  row it marks `Warning` but the five measured by-products of a deploy or a wake. `DSP-IN-05`
  amended. No clause added.
- v1.7 — S285 (DL-309, work-queue 131 parts b and d): the last placing fire is the 23:10 tick, read
  by the fire's tick, and leaves a run 20 minutes before the 23:30 window end; a placed run is
  never held again; each fire's line says what it did. New `DSP-NEV-04` and `DSP-OBS-04`;
  `DSP-TRG-01`, `DSP-IDM-02`, `DSP-TYP-01` (now proven) and `DSP-PERF-01` amended.
- v1.8 — S287 (DL-311, work-queue 92): the brief's book lines, the held names past their
  declared target and the forecast's odds for the book, read from the active Positions and the
  session's held claims by key. New `DSP-OUT-10`; `DSP-DEP-01` and `CAP` amended for the
  `Position` and `BarrierForecast` reads. `DSP-OUT-09` moves back under Outputs: since v1.4 it
  sat under the Prohibitions heading. 46 / 49 → 47 / 50.
- v1.9 — S296 (DL-332, work-queue 146): a held fire stays on the operator's bot until shortly
  before the next fire, so a press is heard, acknowledged and acted on at once. Measured
  2026-11-28: Telegram drops a press nobody reads within minutes and refuses an acknowledgement
  about 15 seconds after the press, so a fire that polled once lost most presses (DL-331). New
  `DSP-TRG-05` and `DSP-PERF-02`; `DSP-STA-02`, `DSP-OBS-04` and `CAP` (`wait_answer`) amended.
  47 / 50 → 49 / 52.
- v1.10 — S297 (DL-333, work-queue 145): a refused send's fault names Telegram's own reason.
  Measured 2026-12-02 on a test bot: Telegram refuses with an HTTP error whose body names the
  reason (`Bad Request: chat not found`, `Unauthorized`, `query is too old ...`); the two notices
  overwrote the transport's word with `telegram_message_id_missing`, and every other call kept only
  `HTTPError`. The held-run notice no longer says the answer is checked every 10 minutes, untrue
  since v1.9. `DSP-FAIL-01` and `DSP-OUT-05` amended; no clause added, 49 / 52 unchanged.
- v1.11 — S298 (DL-334, work-queue 131): every fire leaves one `DispatchFire` record of what it
  did, so a night's fires can be read from the graph; until now a fire that placed nothing left
  only a console line in the log workspace. Measured 2026-12-02: 12 fires a weekday night, each
  line 24 to 52 seconds after its tick, and one `ContainerSensorRead` a fire, which proves it ran
  but not what it did. New `DSP-OBS-05` and `DSP-FAIL-05`; the purpose line, `DSP-IDN-03`'s scope
  sentence and `CAP` (`DispatchFire` owned and written) amended. 49 / 52 → 51 / 54.
- v1.12 — S300 (DL-336, work-queue 120 (b)): the status reader answers the operator's `/status`
  with the newest scheduled run's brief as it reads now, once per ask, to the configured chat
  only. Measured 2026-12-04 on a test bot: a typed message stays queued unread for at least 15
  minutes, where a button press is gone in about 4 (DL-331). New `DSP-IDN-06`, `DSP-IN-06`,
  `DSP-TRG-06`, `DSP-OUT-11`, `DSP-NEV-05`, `DSP-IDM-05`, `DSP-FAIL-06` and `DSP-OBS-06`; the
  purpose line, `DSP-IDN-03`'s scope sentence, `DSP-SEC-02`, `DSP-DEP-01` and `CAP`
  (`StatusRequest`; `read_updates`, `send_status`) amended. 51 / 54 → 59 / 62.
- v1.13 — S301 (DL-337, work-queue 120 (b)): the status reader's job. Measured 2026-12-04: Azure
  accepts the cron `2-59/5 * * * *` (a probe job, read back and deleted); `dispatcher-cron` cost
  A$0.17 in November for about 250 fires of 0.5 vCPU and 1 GiB. New `DSP-TRG-07`, `DSP-SEC-04` and
  `DSP-DEP-02`. 59 / 62 → 62 / 65.
- v1.14 — S302 (DL-338, work-queue 131 (a)): the fleet sleeps once the night's run is done.
  Measured 2026-12-05: the run's last write lands 22:40 to 22:48 UTC and the apps scale in at
  about 23:34, so 16 apps idle about 44 minutes a night, about two thirds of the A$14.73 the apps
  cost from 2026-11-04 to 12-04; on two probe apps a stop and a start answer 202, a call during
  another answers 409, and a start outside the window gives one replica for about six minutes.
  New `DSP-IDN-07`, `DSP-TRG-08`, `DSP-NEV-06`, `DSP-FAIL-07`, `DSP-SEC-05`, `DSP-DEP-03` and
  `DSP-OBS-07`; the purpose line, `DSP-IDN-03`'s scope sentence, `DSP-SEC-03`, `DSP-DEP-01`,
  `DSP-OBS-05` and `CAP` (`container_apps`) amended. 62 / 65 → 69 / 72.
- v1.15 — S304 (DL-341, work-queue 131 (a)): every ARM call is labelled `application/json`.
  Measured 2026-12-07 22:50 to 23:20 UTC: four fires asked all 16 apps to stop and ARM refused every
  call 415, because urllib labels a POST's empty body `application/x-www-form-urlencoded`; the
  probe apps of v1.14 were driven by `az rest`, which labels its calls JSON. Re-measured 2026-12-08
  on a running app: the same request 415, labelled JSON 202. `DSP-SEC-05` amended. 69 / 72.
- v1.16 — S307 (DL-347, work-queue 151): a crash loop the master has escalated is told once a run.
  Measured 2026-12-19: from 2026-12-10 to 12-18 the `operator` app's refused OpenAI key made 457 of
  the sensor's 483 alarms and 24 of its 26 messages carried them, two to four a night; all 457 came at most
  295 s after the app's latest `Escalation`. New `DSP-IDM-06`; `DSP-IDN-05`, `DSP-OUT-07`,
  `DSP-OUT-08`, `DSP-IDM-04`, `DSP-DEP-01`, `DSP-OBS-03` and `CAP` (`Escalation` read) amended.
  69 / 72 → 70 / 73.
- v1.17 — S309 (DL-350, work-queue 152): a degraded night does what its notice says. Measured
  2026-12-25: 11 runs were ever placed degraded, each for the `operator` app alone; each notice said
  *No new buys tonight* and 9 buys went out on 5 of them. The operator chose that only a night whose
  debate cannot run holds its buys. `DSP-OUT-04` and `DSP-OUT-05` amended; no clause added, 70 / 73.
