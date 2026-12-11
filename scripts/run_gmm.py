#!/usr/bin/env python3
from curve_runtime import run_curve
from hierarchical_methods import CurveMethods, configure_gmm

if __name__ == '__main__':
    run_curve('gmm', lambda data, k, args: CurveMethods(data, args).fit('gmm', k), configure_gmm)
