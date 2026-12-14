"""Read-only local feedback analysis for a compiled fly field board.

This inspects a clamped-input operating point, not the coupled animal/world.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
if __package__:
    from .field_board import compile_board
else:
    from field_board import compile_board


def components(program):
    steps = program['steps']
    nodes = {step[0] for step in steps}
    graph = {node: set() for node in nodes}
    for dest, _, args in steps:
        for slot, delay, *_ in args:
            if slot in nodes:
                graph[slot].add(dest)  # Delayed edges still carry feedback.
    seen, index, low, stack, active, groups = {}, 0, {}, [], set(), []

    def visit(v):
        nonlocal index
        seen[v] = low[v] = index; index += 1
        stack.append(v); active.add(v)
        for other in graph[v]:
            if other not in seen:
                visit(other); low[v] = min(low[v], low[other])
            elif other in active:
                low[v] = min(low[v], seen[other])
        if low[v] == seen[v]:
            group = []
            while True:
                other = stack.pop(); active.remove(other); group.append(other)
                if other == v: break
            groups.append(sorted(group))
    for v in sorted(nodes):
        if v not in seen: visit(v)
    cycles = [g for g in groups if len(g) > 1 or g[0] in graph[g[0]]]
    return dict(nodes=len(nodes), edges=sum(len(v) for v in graph.values()),
                cycles=cycles, note='includes delayed and same-tick inter-part edges')


def matrix(part):
    weights = part['weights']; n = weights['n']
    W = np.zeros((n, n), dtype=np.float64)
    sparse = weights['W']
    np.add.at(W, (np.array(sparse['i'], dtype=int), np.array(sparse['j'], dtype=int)), sparse['w'])
    return W


def cell_update(part, state, inputs):
    a = part['weights']; alpha = part['alpha']; W = matrix(part)
    result = (1-alpha) * state + alpha * np.tanh(np.asarray(a['A'])*state + W@state + np.asarray(a['base']))
    fields = np.asarray(a['isf'], dtype=bool)
    result[fields] = (np.asarray(a['fa'])@inputs[0] + np.asarray(a['fb'])@inputs[1])[fields]
    return result


def jacobian(part, state):
    a = part['weights']; alpha = part['alpha']; W = matrix(part)
    nonfield = ~np.asarray(a['isf'], dtype=bool)
    z = np.asarray(a['A'])*state + W@state + np.asarray(a['base'])
    local = W[np.ix_(nonfield, nonfield)] + np.diag(np.asarray(a['A'])[nonfield])
    return (1-alpha)*np.eye(nonfield.sum()) + alpha*(1-np.tanh(z[nonfield])**2)[:, None]*local


def summarize(J):
    eigen = np.linalg.eigvals(J); magnitudes = np.abs(eigen)
    return dict(spectral_radius=float(magnitudes.max(initial=0)),
                singular_gain=float(np.linalg.svd(J, compute_uv=False).max(initial=0)),
                modes_gt_one=int(np.sum(magnitudes > 1 + 1e-8)),
                modes_near_one=int(np.sum(np.abs(magnitudes - 1) <= 1e-3)),
                dominant_eigenvalues=[dict(real=float(v.real), imag=float(v.imag), magnitude=float(abs(v)))
                                      for v in sorted(eigen, key=abs, reverse=True)[:5]])


def analyze(board, inputs, tolerance=1e-10, max_steps=5000):
    if board.get('format') != 'field-board-v1' or board['part']['kernel'] != 'fly_field_adder':
        raise ValueError('Expected field-board-v1 with fly_field_adder')
    part = board['part']; a = part['weights']; state = np.zeros(a['n'])
    nonfield = ~np.asarray(a['isf'], dtype=bool)
    previous = None
    period = None
    for tick in range(max_steps):
        updated = cell_update(part, state, inputs)
        residual = float(np.max(np.abs(updated-state)))
        cycle_residual = float(np.max(np.abs(updated-previous))) if previous is not None else float('inf')
        previous = state
        state = updated
        if residual <= tolerance:
            period = 1; break
        if tick >= 20 and cycle_residual <= tolerance:
            period = 2; break
    # Measure the actual fixed-point residual after the final update.
    residual = float(np.max(np.abs(cell_update(part, state, inputs)-state)))
    converged = period is not None
    cell = dict(recurrent_points=int(nonfield.sum()), total_points=int(a['n']),
                alpha=part['alpha'], input_arrows=np.asarray(inputs).tolist(),
                converged=converged, period=period, iterations=tick+1, fixed_point_residual=residual)
    if converged:
        J = jacobian(part, state)
        phases = [state]
        if period == 2:
            next_state = cell_update(part, state, inputs)
            phases.append(next_state)
            cell['periodic_residual'] = float(np.max(np.abs(cell_update(part, next_state, inputs)-state)))
            J = jacobian(part, next_state) @ J
        if 'rd' in a and 'sl' in a:
            read = np.asarray(a['rd']); output = np.asarray(a['sl']) == 1
            cell['output_arrows'] = [(phase[output, None] * read[output]).sum(axis=0).tolist() for phase in phases]
            if period == 2:
                cell['output_phase_difference'] = float(np.linalg.norm(np.subtract(*cell['output_arrows'])))
        cell['spectrum_horizon_ticks'] = period
        cell.update(summarize(J))
        # Compare derivatives of each state coordinate against central differences.
        indices = np.flatnonzero(nonfield); eps = 1e-6
        measured = np.empty_like(J)
        for column, idx in enumerate(indices):
            up = state.copy(); down = state.copy(); up[idx] += eps; down[idx] -= eps
            for _ in range(period):
                up = cell_update(part, up, inputs); down = cell_update(part, down, inputs)
            measured[:, column] = (up[nonfield] - down[nonfield]) / (2*eps)
        cell['finite_difference_max_error'] = float(np.max(np.abs(J-measured)))
    return dict(format='field-criticality-report-v1', part=part['seed'], density=part['density'],
                graph=components(board['program']), cell=cell,
                scope='One cell at clamped constant inputs, initialized from zero; spectrum is over the reported period. Inter-part and body feedback are not linearized.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('descriptor', type=Path)
    parser.add_argument('--seed', type=int)
    parser.add_argument('--density', type=float)
    parser.add_argument('--input', type=float, nargs=4, default=[0., 0., 0., 0.],
                        metavar=('A_X', 'A_Y', 'B_X', 'B_Y'), help='constant clamped input arrows')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    descriptor = json.loads(args.descriptor.read_text(encoding='utf-8'))
    if args.seed is not None: descriptor['part']['seed'] = args.seed
    if args.density is not None:
        descriptor['part']['density'] = int(args.density) if args.density.is_integer() else args.density
    board = compile_board(descriptor)
    inputs = np.asarray(args.input, dtype=float).reshape(2, 2)
    if not np.isfinite(inputs).all(): parser.error('Inputs must be finite')
    report = analyze(board, inputs)
    output = json.dumps(report, indent=2, allow_nan=False) + '\n'
    if args.out:
        with args.out.open('x', encoding='utf-8') as f: f.write(output)
    print(output, end='')


if __name__ == '__main__':
    main()
