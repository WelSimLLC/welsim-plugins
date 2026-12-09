# 08 · File-coupled external program (runnable end-to-end)
WELSIM side + `fake_solver.py` partner stub, so the full co-sim loop runs on a
clean machine. The stub documents the file contract: T.csv in, flux.csv out,
exit code + stderr as the failure channel. Swap `PARTNER` for your exe.
