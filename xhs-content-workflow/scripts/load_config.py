#!/usr/bin/env python3
import json
import os
from pathlib import Path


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


def load_config() -> dict:
    env_path = Path(os.getenv('XHS_WORKFLOW_ENV', '.env'))
    file_cfg = load_env_file(env_path) if env_path.exists() else {}
    def pick(key, default=''):
        return os.getenv(key) or file_cfg.get(key, default)
    return {
        'content_source_root': pick('CONTENT_SOURCE_ROOT'),
        'image_provider': pick('IMAGE_PROVIDER'),
        'image_base_url': pick('IMAGE_BASE_URL'),
        'image_model_id': pick('IMAGE_MODEL_ID'),
        'image_api_key': pick('IMAGE_API_KEY'),
        'publish_adapter': pick('PUBLISH_ADAPTER'),
        'publish_base_url': pick('PUBLISH_BASE_URL'),
        'publish_mode': pick('PUBLISH_MODE', 'preview'),
        'login_qr_callback_channel': pick('LOGIN_QR_CALLBACK_CHANNEL'),
        'login_qr_feishu_target': pick('LOGIN_QR_FEISHU_TARGET'),
        'login_qr_sender_command': pick('LOGIN_QR_SENDER_COMMAND'),
        'monitor_interval_hours': pick('MONITOR_INTERVAL_HOURS', '4'),
    }


if __name__ == '__main__':
    print(json.dumps(load_config(), ensure_ascii=False, indent=2))
