#!/usr/bin/env python3
import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

import requests

CONFIG_PATH = Path.home() / '.leaflow-image' / '.env'
IMAGE_RE = re.compile(r'!\[[^\]]*\]\((https?://[^)]+)\)')
URL_RE = re.compile(r'(https?://\S+\.(?:png|jpg|jpeg|webp))')


def load_env_file(path: Path) -> dict:
    cfg = {}
    if not path.exists():
        return cfg
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


def get_config() -> dict:
    file_cfg = load_env_file(CONFIG_PATH)
    return {
        'api_key': os.getenv('LEAFLOW_API_KEY') or file_cfg.get('LEAFLOW_API_KEY', ''),
        'base_url': os.getenv('LEAFLOW_BASE_URL') or file_cfg.get('LEAFLOW_BASE_URL', ''),
        'model_id': os.getenv('LEAFLOW_MODEL_ID') or file_cfg.get('LEAFLOW_MODEL_ID', ''),
    }


def write_config(api_key: str, base_url: str, model_id: str) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(
        f'LEAFLOW_API_KEY={api_key}\nLEAFLOW_BASE_URL={base_url}\nLEAFLOW_MODEL_ID={model_id}\n',
        encoding='utf-8'
    )


def extract_image_url(content: str) -> str:
    m = IMAGE_RE.search(content or '')
    if m:
        return m.group(1)
    m = URL_RE.search(content or '')
    if m:
        return m.group(1)
    return ''


def call_api(prompt: str, model_id: str, base_url: str, api_key: str) -> dict:
    payload = {
        'model': model_id,
        'messages': [
            {'role': 'user', 'content': prompt}
        ],
        'stream': False,
        'modalities': ['text', 'image'],
    }
    r = requests.post(
        base_url,
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        },
        json=payload,
        timeout=180,
    )
    try:
        data = r.json()
    except Exception:
        data = {'raw': r.text}
    return {'status_code': r.status_code, 'data': data}


def cmd_init(args):
    api_key = args.api_key or ''
    base_url = args.base_url or ''
    model_id = args.model_id or ''
    if not api_key:
        print(json.dumps({'status': 'error', 'error': 'api_key required for init'}, ensure_ascii=False))
        sys.exit(2)
    write_config(api_key, base_url, model_id)
    masked = api_key[:8] + '...' + api_key[-4:] if len(api_key) > 12 else '***'
    print(json.dumps({
        'status': 'ok',
        'config': {
            'path': str(CONFIG_PATH),
            'base_url': base_url,
            'model_id': model_id,
            'api_key': masked,
        }
    }, ensure_ascii=False, indent=2))


def cmd_check(_args):
    cfg = get_config()
    missing = [k for k, v in cfg.items() if not v]
    masked = cfg['api_key'][:8] + '...' + cfg['api_key'][-4:] if cfg['api_key'] else ''
    print(json.dumps({
        'status': 'ok' if not missing else 'incomplete',
        'config_path': str(CONFIG_PATH),
        'missing': missing,
        'base_url': cfg['base_url'],
        'model_id': cfg['model_id'],
        'api_key': masked,
    }, ensure_ascii=False, indent=2))
    if missing:
        sys.exit(1)


def cmd_generate(args):
    cfg = get_config()
    for k, v in cfg.items():
        if not v:
            print(json.dumps({'status': 'error', 'error': f'missing config: {k}'}, ensure_ascii=False))
            sys.exit(2)

    result = call_api(args.prompt, cfg['model_id'], cfg['base_url'], cfg['api_key'])
    data = result['data']
    if result['status_code'] >= 400:
        print(json.dumps({'status': 'error', 'http_status': result['status_code'], 'response': data}, ensure_ascii=False, indent=2))
        sys.exit(1)

    content = ''
    try:
        content = data['choices'][0]['message']['content']
    except Exception:
        pass
    image_url = extract_image_url(content)
    saved_file = ''
    if image_url and not args.no_download:
        out_dir = Path(args.output_dir or Path.cwd())
        out_dir.mkdir(parents=True, exist_ok=True)
        stem = args.output_name or f"leaflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        ext = Path(image_url.split('?')[0]).suffix or '.png'
        out_path = out_dir / f'{stem}{ext}'
        img = requests.get(image_url, timeout=180)
        img.raise_for_status()
        out_path.write_bytes(img.content)
        saved_file = str(out_path)

    print(json.dumps({
        'status': 'ok',
        'model_id': cfg['model_id'],
        'base_url': cfg['base_url'],
        'image_url': image_url,
        'saved_file': saved_file,
        'content': content,
        'raw_response': data,
    }, ensure_ascii=False, indent=2))


def main():
    p = argparse.ArgumentParser(description='Leaflow OpenAI-compatible image generation wrapper.')
    sub = p.add_subparsers(dest='cmd', required=True)

    s = sub.add_parser('init')
    s.add_argument('--api-key', required=True)
    s.add_argument('--base-url', required=True)
    s.add_argument('--model-id', required=True)

    sub.add_parser('check')

    g = sub.add_parser('generate')
    g.add_argument('prompt')
    g.add_argument('--output-dir')
    g.add_argument('--output-name')
    g.add_argument('--no-download', action='store_true')

    args = p.parse_args()
    if args.cmd == 'init':
        cmd_init(args)
    elif args.cmd == 'check':
        cmd_check(args)
    elif args.cmd == 'generate':
        cmd_generate(args)


if __name__ == '__main__':
    main()
