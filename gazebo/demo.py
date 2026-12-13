"""Run the Gazebo bench using the original C++ INT8 model at each request."""

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import threading
import time

from bench import DIGITS, GLYPHS, HIDDEN_Z, LED_X, LED_Y, LED_Z, SEGMENTS, SEG_Z, WEIGHTS, WORLD, WORLD_FILE

PARTITION = 'binaryled_ai_bench_v1'
os.environ['GZ_PARTITION'] = PARTITION
PROJECT = Path(__file__).resolve().parents[1]
CACHE = Path.home() / '.cache/binaryled-ai-gazebo'
EXE = CACHE / 'infer_binary'


def build_host():
    firmware = PROJECT / 'firmware'
    runner = Path(__file__).with_name('infer_host.cpp')
    inputs = [runner, *(firmware / name for name in (
        'tiny_runtime.cpp', 'tiny_runtime.h', 'model_data.h', 'protocol.h',
    ))]
    if not EXE.is_file() or any(path.stat().st_mtime > EXE.stat().st_mtime for path in inputs):
        temporary = EXE.with_name('infer_binary.tmp')
        subprocess.run(['g++', '-std=c++17', '-O2', '-I', str(firmware), str(runner),
                        str(firmware / 'tiny_runtime.cpp'), '-o', str(temporary)], check=True, timeout=30)
        temporary.replace(EXE)


def start(parent_pipe=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    with (CACHE / 'launch.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError('Gazebo demo is already active') from error
        build_host()
        with (CACHE / 'gazebo.log').open('w') as log:
            child = subprocess.Popen(['gz', 'sim', '-r', '-v', '3', str(WORLD_FILE)],
                                     stdout=log, stderr=subprocess.STDOUT, start_new_session=True)

            def stop_child(*_):
                if child.poll() is None:
                    os.killpg(child.pid, signal.SIGTERM)

            for sig in (signal.SIGINT, signal.SIGTERM):
                signal.signal(sig, stop_child)
            if parent_pipe:
                def stop_on_parent_close():
                    sys.stdin.buffer.read()
                    stop_child()

                threading.Thread(target=stop_on_parent_close, daemon=True).start()
            try:
                return child.wait()
            finally:
                stop_child()


def placements(number, bits):
    updates = {f'led_on_{w}': (x, LED_Y, LED_Z if bit == '1' else HIDDEN_Z)
               for w, x, bit in zip(WEIGHTS, LED_X, bits)}
    for (name, x, y), char in zip(DIGITS, str(number).rjust(3) + bits):
        enabled = '' if char == ' ' else GLYPHS[int(char)]
        for segment, (dx, dy, _, _) in SEGMENTS.items():
            updates[f'{name}_{segment}'] = (x+dx, y+dy, SEG_Z if segment in enabled else HIDDEN_Z)
    return updates


def apply(updates):
    from gz.msgs10.boolean_pb2 import Boolean
    from gz.msgs10.pose_v_pb2 import Pose_V
    from gz.transport13 import Node

    node = Node()
    request = Pose_V()
    for name, (x, y, z) in updates.items():
        pose = request.pose.add(name=name)
        pose.position.x, pose.position.y, pose.position.z = x, y, z
        pose.orientation.w = 1
    observed = {}

    def poses(message):
        observed.update({pose.name: (pose.position.x, pose.position.y, pose.position.z)
                         for pose in message.pose if pose.name in updates})

    if not node.subscribe(Pose_V, f'/world/{WORLD}/pose/info', poses):
        raise RuntimeError('Cannot subscribe to Gazebo model poses')
    ok, reply = node.request(f'/world/{WORLD}/set_pose_vector', request, Pose_V, Boolean, 2500)
    if not ok or not reply.data:
        raise RuntimeError('Gazebo did not accept the display update')
    end = time.monotonic() + 2.5
    while time.monotonic() < end:
        if all(name in observed and all(abs(a-b) < .001 for a, b in zip(observed[name], xyz))
               for name, xyz in updates.items()):
            return observed
        time.sleep(.025)
    unmatched = [name for name, xyz in updates.items() if observed.get(name) != xyz]
    raise RuntimeError(f'Gazebo display pose readback failed: {unmatched[:5]}')


def infer_and_display(number):
    if not re.fullmatch(r'[0-9]{1,3}', number) or int(number) > 255:
        raise ValueError('Expected one decimal number in 0..255')
    try:
        process = subprocess.run([str(EXE), number], capture_output=True, text=True, check=True, timeout=5)
        result = json.loads(process.stdout)
        bits = result['bits']
        if result['number'] != int(number) or not re.fullmatch(r'[01]{8}', bits):
            raise ValueError('Invalid TinyStories inference response')
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        updates = placements('', '00000000')
        apply({name: (x, y, HIDDEN_Z) for name, (x, y, _) in updates.items()})
        raise
    observed = apply(placements(result['number'], bits))
    result['led_readback'] = ''.join('1' if observed[f'led_on_{w}'][2] > 0 else '0' for w in WEIGHTS)
    result['oled_verified'] = True
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('start', 'show', 'stop'))
    parser.add_argument('number', nargs='?')
    parser.add_argument('--parent-pipe', action='store_true')
    args = parser.parse_args()
    if args.mode == 'start':
        return start(args.parent_pipe)
    if args.mode == 'show':
        if args.number is None:
            parser.error('show requires a decimal value')
        with (CACHE / 'display.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            print(json.dumps(infer_and_display(args.number)))
    if args.mode == 'stop':
        from gz.msgs10.boolean_pb2 import Boolean
        from gz.msgs10.server_control_pb2 import ServerControl
        from gz.transport13 import Node
        Node().request('/server_control', ServerControl(stop=True), ServerControl, Boolean, 1000)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
