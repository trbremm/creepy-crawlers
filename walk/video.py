"""Render a saved controller walking: python video.py runs/<name>.npz [seed] [cmd]  -> results/<name>_s<seed>.mp4
Uses the best-by-evaluation parameters. Also prints the episode's return, length, distance and speed."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import controllers as C, es


def render(path, seed=0, cmd=None, steps=1000, key='best', out=None):
    import gymnasium as gym, imageio
    z = np.load(path, allow_pickle=True); spec = tuple(z['spec']); spec = (str(spec[0]), bool(spec[1]), int(spec[2]), int(spec[3]))
    ctrl = C.make(*spec); theta = z[key]
    env = gym.make('Walker2d-v5', render_mode='rgb_array', width=480, height=320, camera_name='track')   # camera follows the walker; es._env = env
    import mujoco; u = env.unwrapped
    env._feet = [mujoco.mj_name2id(u.model, mujoco.mjtObj.mjOBJ_BODY, n) for n in ('foot', 'foot_left')]
    obs, _ = env.reset(seed=seed); ctrl.reset(theta, np.random.default_rng(seed)); frames, ret, x0 = [], 0.0, float(u.data.qpos[0])
    for t in range(1, steps + 1):
        a = ctrl.act(C.sense(obs, es.contacts(env)), 0.0 if cmd is None else cmd / 3)
        obs, r, term, trunc, info = env.step(a); ret += r
        if t % 3 == 0: frames.append(env.render())          # 125 Hz control -> about 42 frames per second of simulated time
        if term or trunc: break
    out = out or f"{HERE}/results/{os.path.basename(path)[:-4]}_s{seed}{'' if cmd is None else f'_v{cmd}'}.mp4"
    imageio.mimsave(out, frames, fps=42, macro_block_size=None); dist = float(u.data.qpos[0]) - x0
    print(f'{out}: return {ret:.0f}, {t} steps, {dist:.1f} m, {dist / (t * C.DT):.2f} m/s'); env.close(); es._env = None
    return out


if __name__ == '__main__':
    render(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0, float(sys.argv[3]) if len(sys.argv) > 3 else None)
