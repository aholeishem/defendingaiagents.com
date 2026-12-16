#!/usr/bin/env python3
"""Rewrite every figure of the agent-evals blog series: python3 tools/evalfigs/make.py"""
import importlib
import computed
import part1

def main():
    part1.fig_timeline(); part1.fig_coverage(); part1.fig_dividing_line()
    for n in (2, 3, 4, 5, 6):
        importlib.import_module(f"part{n}").build()
    computed.fig_pass_curves()
    exact, vals, counts = computed.fig_float_orders()
    computed.fig_compounding()
    computed.fig_se_vs_k()
    print("float: exact", exact, "distinct", len(vals), "min", vals.min(), "max", vals.max())
    pop, res = computed.hetero_example()
    print("hetero", {k: (round(a,3), round(b,3)) for k,(a,b) in res.items()})
    for n in (25,50,100,200):
        print("SE n=%d k=1 %.4f k=5 %.4f k=inf %.4f" % (n, computed.benchmark_se(n,1), computed.benchmark_se(n,5), computed.benchmark_se(n,10**9)))

if __name__ == "__main__":
    main()
