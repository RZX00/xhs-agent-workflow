#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from typing import Sequence

from camoufox.sync_api import Camoufox
from xhs_cli.auth import cookie_str_to_dict, get_saved_cookie_string

DEFAULT_VISIBILITY = '公开可见'
SUPPORTED_VISIBILITY = {'公开可见', '仅自己可见', '仅互关好友可见'}
DEFAULT_PUBLISH_URL = 'https://creator.xiaohongshu.com/publish/publish'


def _normalize_content(content: str, tags: Sequence[str]) -> str:
    content = content.strip()
    cleaned_tags = [t.strip().lstrip('#') for t in tags if t and t.strip()]
    if cleaned_tags:
        hashtags = ' '.join(f'#{t}' for t in cleaned_tags)
        if hashtags not in content:
            content = f'{content}\n\n{hashtags}' if content else hashtags
    return content


def _select_visibility(page, visibility: str) -> None:
    if not visibility or visibility == DEFAULT_VISIBILITY:
        return
    if visibility not in SUPPORTED_VISIBILITY:
        raise RuntimeError(f'Unsupported visibility: {visibility}')

    current_locators = [
        page.locator('.publish-page-content-settings-content').get_by_text(DEFAULT_VISIBILITY, exact=True),
        page.get_by_text(DEFAULT_VISIBILITY, exact=True),
    ]
    for loc in current_locators:
        try:
            if loc.count() > 0:
                loc.first.click(timeout=3000)
                page.wait_for_timeout(800)
                break
        except Exception:
            continue
    else:
        raise RuntimeError('Failed to open visibility selector')

    option = page.get_by_text(visibility, exact=True)
    if option.count() <= 0:
        raise RuntimeError(f'Visibility option not found: {visibility}')
    option.last.click(timeout=3000)
    page.wait_for_timeout(800)


def publish_note(
    title: str,
    content: str,
    images: Sequence[str],
    tags: Sequence[str] = (),
    visibility: str = DEFAULT_VISIBILITY,
    publish_url: str = DEFAULT_PUBLISH_URL,
    headless: bool = True,
    debug_dir: Path | None = None,
) -> dict:
    cookie = get_saved_cookie_string()
    if not cookie:
        raise RuntimeError('No saved Xiaohongshu cookie found. Run xhs login first or provide a QR-login step in the workflow.')
    cookie_dict = cookie_str_to_dict(cookie)

    image_paths = [str(Path(p).expanduser().resolve()) for p in images]
    for p in image_paths:
        if not Path(p).is_file():
            raise FileNotFoundError(f'Image not found: {p}')

    title = title.strip()
    content = _normalize_content(content, tags)

    if debug_dir:
        debug_dir.mkdir(parents=True, exist_ok=True)

    with Camoufox(headless=headless) as browser:
        page = browser.new_page(viewport={'width': 1440, 'height': 2200})
        page.context.add_cookies(
            [{'name': k, 'value': v, 'domain': '.xiaohongshu.com', 'path': '/'} for k, v in cookie_dict.items()]
        )
        page.goto(publish_url, wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(5000)

        page.get_by_text('上传图文', exact=True).last.click()
        page.wait_for_timeout(2500)

        page.locator(
            'input[type=file][accept*=".jpg"], input[type=file][accept*=".jpeg"], '
            'input[type=file][accept*=".png"], input[type=file][accept*=".webp"], '
            'input[type=file][accept*="image"]'
        ).first.set_input_files(image_paths)
        page.wait_for_timeout(12000)

        page.locator('input[placeholder*="填写标题"]').first.fill(title)
        page.wait_for_timeout(800)

        editor = page.locator('.tiptap.ProseMirror').first
        editor.click()
        page.keyboard.type(content)
        page.wait_for_timeout(1000)

        page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        page.wait_for_timeout(1200)

        _select_visibility(page, visibility)

        page.locator('.publish-page-publish-btn button', has_text='发布').last.click()
        page.wait_for_timeout(8000)

        result = {
            'url': page.url,
            'title': page.title(),
            'published': 'published=true' in page.url,
            'visibility': visibility,
            'body_tail': (page.text_content('body') or '')[-1200:],
        }

        if debug_dir:
            page.screenshot(path=str(debug_dir / 'xhs-publish-result.png'), full_page=True)
            (debug_dir / 'xhs-publish-result.json').write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8'
            )

        return result


def main() -> int:
    parser = argparse.ArgumentParser(description='Publish a Xiaohongshu image note via the current creator-page DOM.')
    parser.add_argument('--title', required=True)
    parser.add_argument('--content', required=True)
    parser.add_argument('--image', dest='images', action='append', required=True)
    parser.add_argument('--tag', action='append', default=[])
    parser.add_argument('--visibility', default=DEFAULT_VISIBILITY)
    parser.add_argument('--publish-url', default=DEFAULT_PUBLISH_URL)
    parser.add_argument('--debug-dir')
    parser.add_argument('--headed', action='store_true', help='Run with a visible browser window')
    args = parser.parse_args()

    debug_dir = Path(args.debug_dir).expanduser() if args.debug_dir else None
    result = publish_note(
        args.title,
        args.content,
        args.images,
        tags=args.tag,
        visibility=args.visibility,
        publish_url=args.publish_url,
        headless=not args.headed,
        debug_dir=debug_dir,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get('published') else 1


if __name__ == '__main__':
    raise SystemExit(main())
