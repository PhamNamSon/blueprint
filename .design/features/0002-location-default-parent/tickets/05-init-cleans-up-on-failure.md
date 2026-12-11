# 05: `init` cleans up after a mid-write failure

**What to build:** If any write fails after the project directory has been
created — a failed `mkdir`, a failed file write, a permissions error, a full
disk — `init` removes everything this run created and exits `1`. A non-zero
exit therefore always means the disk is unchanged. If the cleanup itself
fails, the command still exits `1` and reports the original error rather than
masking it with the cleanup failure.

**Blocked by:** 03: `init` accepts a named first feature and `--location`;
04: `init` refuses and reports bad state

**Status:** ready-for-agent

- [x] A failure after the project directory is created removes the project directory and everything built inside it
- [x] Nothing created by the failed run survives on disk
- [x] Exit code is `1` on a mid-write failure
- [x] A failure during cleanup still exits `1` and reports the original error
- [x] A successful run is unaffected — no cleanup path executes
