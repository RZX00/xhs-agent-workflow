#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

from load_config import load_config

HERE = Path(__file__).resolve().parent
DIRECT_SCRIPT = HERE / 'publish_via_camoufox.py'
DEFAULT_VISIBILITY = '公开可见'
SUPPORTED_VISIBILITY = {DEFAULT_VISIBILITY, '仅自己可见', '仅互关好友可见'}


def _clean_tags(tags: list[str]) -> list[str]:
    cleaned: list[str] = []
    seen: set[str] = set()
    for tag in tags:
        value = str(tag or '').strip().lstrip('#').strip()
        if not value:
            continue
        key = value.casefold()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(value)
    return cleaned


def _normalize_content(content: str, tags: list[str]) -> str:
    content = content.strip()
    if not tags:
        return content
    hashtags = ' '.join(f'#{tag}' for tag in tags)
    if hashtags in content:
        return content
    return f'{content}\n\n{hashtags}' if content else hashtags


def _run(cmd: list[str], *, input_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        input=input_text,
        text=True,
        capture_output=True,
        check=True,
    )


def _api_runner_from_config() -> list[str]:
    cfg = load_config()
    custom = str(cfg.get('xhs_api_python') or '').strip()
    if custom:
        return shlex.split(custom)
    return [sys.executable]


def _resolve_topics(tags: list[str]) -> dict[str, Any]:
    if not tags:
        return {'topics': [], 'missing': []}

    code = r'''
import json, sys
from xhs_cli.client import XhsClient
from xhs_cli.command_normalizers import select_topic_payload
from xhs_cli.cookies import load_saved_cookies

tags = json.loads(sys.stdin.read())
cookies = load_saved_cookies()
if not cookies:
    raise SystemExit('No saved Xiaohongshu cookies found for API topic resolution.')
client = XhsClient(cookies)
resolved = []
missing = []
seen = set()
for tag in tags:
    try:
        topic_data = client.search_topics(tag)
        payloads = select_topic_payload(topic_data, tag)
    except Exception:
        payloads = []
    if not payloads:
        missing.append(tag)
        continue
    first = payloads[0]
    key = first.get('id') or first.get('name') or tag
    if key in seen:
        continue
    seen.add(key)
    resolved.append(first)
print(json.dumps({'topics': resolved, 'missing': missing}, ensure_ascii=False))
'''
    proc = _run(_api_runner_from_config() + ['-c', code], input_text=json.dumps(tags, ensure_ascii=False))
    return json.loads(proc.stdout or '{}')


def _publish_via_api(*, title: str, content: str, images: list[str], tags: list[str], visibility: str) -> dict[str, Any]:
    if visibility not in SUPPORTED_VISIBILITY:
        raise RuntimeError(f'Unsupported visibility: {visibility}')
    if visibility == '仅互关好友可见':
        raise RuntimeError('API engine currently does not support 仅互关好友可见. Use browser/direct path instead.')

    topic_info = _resolve_topics(tags)
    payload = {
        'title': title,
        'desc': content,
        'images': images,
        'topics': topic_info['topics'],
        'is_private': visibility == '仅自己可见',
    }

    code = r'''
import json, sys
from xhs_cli.client import XhsClient
from xhs_cli.cookies import load_saved_cookies

payload = json.loads(sys.stdin.read())
cookies = load_saved_cookies()
if not cookies:
    raise SystemExit('No saved Xiaohongshu cookies found for API publish.')
client = XhsClient(cookies)
file_ids = []
for img_path in payload['images']:
    permit = client.get_upload_permit()
    client.upload_file(permit['fileId'], permit['token'], img_path)
    file_ids.append(permit['fileId'])
result = client.create_image_note(
    title=payload['title'],
    desc=payload['desc'],
    image_file_ids=file_ids,
    topics=payload.get('topics') or [],
    is_private=bool(payload.get('is_private')),
)
print(json.dumps({'resolved_topics': payload.get('topics') or [], 'result': result}, ensure_ascii=False))
'''
    proc = _run(_api_runner_from_config() + ['-c', code], input_text=json.dumps(payload, ensure_ascii=False))
    return json.loads(proc.stdout or '{}')


def _publish_via_direct(*, title: str, content: str, images: list[str], tags: list[str], visibility: str, debug_dir: str | None, headed: bool) -> dict[str, Any]:
    cmd = [
        sys.executable,
        str(DIRECT_SCRIPT),
        '--title',
        title,
        '--content',
        content,
        '--visibility',
        visibility,
    ]
    for image in images:
        cmd += ['--image', image]
    for tag in tags:
        cmd += ['--tag', tag]
    if debug_dir:
        cmd += ['--debug-dir', debug_dir]
    if headed:
        cmd += ['--headed']

    proc = _run(cmd)
    return json.loads(proc.stdout or '{}')


def main() -> None:
    cfg = load_config()

    p = argparse.ArgumentParser(description='Stable post-MCP publish wrapper for the public XHS workflow.')
    p.add_argument('--title', required=True)
    p.add_argument('--content', required=True, help='Use real newlines, not literal /n or \\n')
    p.add_argument('--image', required=True, action='append', help='Local image path')
    p.add_argument('--tag', action='append', default=[], help='Repeatable tag/topic')
    p.add_argument('--visibility', default=cfg.get('publish_visibility') or DEFAULT_VISIBILITY)
    p.add_argument('--engine', choices=['auto', 'direct', 'api'], default=cfg.get('publish_engine') or 'auto')
    p.add_argument('--debug-dir')
    p.add_argument('--headed', action='store_true')
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args()

    if '/n' in args.content or '\\n' in args.content:
        print('Refusing to publish: content still contains literal /n or \\n placeholders.', file=sys.stderr)
        sys.exit(2)

    images = [str(Path(img).expanduser().resolve()) for img in args.image]
    for image in images:
        if not Path(image).is_file():
            print(f'Image not found: {image}', file=sys.stderr)
            sys.exit(2)

    tags = _clean_tags(args.tag)
    selected_engine = args.engine
    if selected_engine == 'auto':
        selected_engine = 'api' if tags else 'direct'

    payload = {
        'title': args.title,
        'content': args.content,
        'normalized_content': _normalize_content(args.content, tags),
        'images': images,
        'visibility': args.visibility,
        'tags': tags,
        'engine': args.engine,
        'selected_engine': selected_engine,
    }

    if args.dry_run:
        if selected_engine == 'api':
            payload['topic_resolution'] = _resolve_topics(tags)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    if selected_engine == 'direct':
        try:
            result = _publish_via_direct(
                title=args.title,
                content=args.content,
                images=images,
                tags=tags,
                visibility=args.visibility,
                debug_dir=args.debug_dir,
                headed=args.headed,
            )
            print(json.dumps({'engine': 'direct', 'result': result}, ensure_ascii=False, indent=2))
            return
        except Exception as exc:
            if args.engine != 'auto':
                raise
            result = _publish_via_api(
                title=args.title,
                content=payload['normalized_content'],
                images=images,
                tags=tags,
                visibility=args.visibility,
            )
            print(json.dumps({'engine': 'api-fallback', 'fallback_reason': str(exc), **result}, ensure_ascii=False, indent=2))
            return

    if selected_engine == 'api':
        result = _publish_via_api(
            title=args.title,
            content=payload['normalized_content'],
            images=images,
            tags=tags,
            visibility=args.visibility,
        )
        print(json.dumps({'engine': 'api', **result}, ensure_ascii=False, indent=2))
        return

    raise RuntimeError(f'Unsupported engine: {selected_engine}')


if __name__ == '__main__':
    main()
