#!/usr/bin/env python3
import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

from load_config import load_config


def main():
    p = argparse.ArgumentParser(description='Send a login QR image to the configured callback channel.')
    p.add_argument('image_path', help='Path to the QR image file')
    p.add_argument('--caption', default='请扫码完成登录')
    args = p.parse_args()

    image_path = Path(args.image_path)
    if not image_path.exists():
        raise SystemExit(f'Image file not found: {image_path}')

    cfg = load_config()
    channel = cfg.get('login_qr_callback_channel')
    sender = cfg.get('login_qr_sender_command')

    if channel != 'feishu':
        raise SystemExit(f'Unsupported callback channel: {channel!r}. Public workflow currently implements Feishu first.')
    if not sender:
        raise SystemExit('Missing LOGIN_QR_SENDER_COMMAND in config.')

    cmd = shlex.split(sender) + ['--to', cfg.get('login_qr_feishu_target', ''), '--image', str(image_path), '--text', args.caption]
    subprocess.run(cmd, check=True)
    print(f'Sent QR image through {channel}: {image_path}')


if __name__ == '__main__':
    main()
