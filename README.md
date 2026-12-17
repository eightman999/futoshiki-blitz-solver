# futoshiki-blitz-solver

[![make.fun u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/eightman999/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/eightman999/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

An entry for [make.fun's u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

`main.py` solves every Futoshiki puzzle in each `/input/<id>.in` file (T puzzles of N x N with K inequality constraints) and writes the solved grids to `/output/<id>.out`. Domains are bitmasks; propagation removes singleton values from row and column peers, applies hidden singles, and carries inequality bounds through empty cells (a cell below another keeps only values under that cell's maximum, and vice versa), then a most-constrained-cell search finishes the grid.
