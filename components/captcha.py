# -*- coding: utf-8 -*-
"""图片验证码 + 短信验证码适配层（2026-12-16）。

本轮只启用**图片验证码**。用户拍板口径（AskUserQuestion 两轮确认）：
  1. 账号体系不变：仍是「用户名 + 密码 + 设备指纹」，只在**绑定弹窗与登录弹窗**
     各加一道图片验证码闸门；手机号不作为登录凭据。
  2. 校验分层：api 模式（线上 Streamlit Cloud + Render 后端）由**后端签发
     challenge_id 并在 /bind、/login 里校验**；supabase 直连 / local 模式没有
     后端可用，就在 Streamlit 服务端 session_state 里本地判（不对外暴露，
     没有"绕过弹窗直接 POST"的风险，因为根本没有公开 HTTP 接口）。
  3. 短信服务资质与密钥暂时没有 → **本轮不接短信**，只把 SmsProvider 抽成
     可插拔接口占位；local 模式跳过短信。

为什么必须"后端签发 + 后端校验"：后端 /api/account/* 是无需认证的公开接口，
只把答案放前端判的话，绕过弹窗直接 POST /bind 依然能绑定成功，验证码形同虚设。
challenge 是 5 分钟短时效凭据，存后端进程内即可——Render 免费版休眠导致丢失的
代价仅是"刷新一张图"，与验证码本身的交互一致，比为此新增生产库表 + Alembic
迁移便宜得多。
"""

from __future__ import annotations

import base64
import io
import random
import secrets
import time
from dataclasses import dataclass
from typing import Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

CAPTCHA_TTL_SECONDS = 300          # 5 分钟
CAPTCHA_LENGTH = 4
# 剔除易混淆的 0/O/1/I/L，减少用户输错
_ALPHABET = '23456789ABCDEFGHJKMNPQRSTUVWXYZ'
_FONT_CANDIDATES = (
    'C:/Windows/Fonts/arial.ttf',
    'C:/Windows/Fonts/msyh.ttc',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    'DejaVuSans-Bold.ttf',
)


@dataclass
class CaptchaChallenge:
    """一次验证码挑战。

    answer 只有 local/supabase 模式才有值；api 模式答案留在后端，前端只拿
    challenge_id + 图片，提交时把 id 和用户输入的码透传给后端校验。
    """
    challenge_id: str
    image_bytes: bytes
    answer: Optional[str] = None
    source: str = 'local'          # 'local' | 'api'
    created_ts: float = 0.0

    @property
    def expired(self) -> bool:
        return time.time() - self.created_ts > CAPTCHA_TTL_SECONDS

    @property
    def image_b64(self) -> str:
        return base64.b64encode(self.image_bytes).decode('ascii')


def _load_font(size: int):
    """云端 Linux 不一定有中文字体；逐个试，全失败用 Pillow 内置位图字体兜底。"""
    for path in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    try:
        return ImageFont.load_default(size=size)   # Pillow >= 10
    except TypeError:
        return ImageFont.load_default()


def generate_image(code: str) -> bytes:
    """用 Pillow 画一张带干扰线/噪点/字符抖动的 PNG，返回字节。"""
    w, h = 168, 56
    img = Image.new('RGB', (w, h), (244, 247, 252))
    draw = ImageDraw.Draw(img)

    # 噪点：数量固定比例，保证不同运行环境下难度一致
    for _ in range(220):
        x, y = random.randrange(w), random.randrange(h)
        draw.point((x, y), fill=(random.randrange(170, 225),) * 3)

    # 干扰线：浅于字符，避免盖住答案
    for _ in range(4):
        draw.line(
            [(random.randrange(w), random.randrange(h)),
             (random.randrange(w), random.randrange(h))],
            fill=(random.randrange(180, 220),) * 3, width=1)

    font = _load_font(30)
    for i, ch in enumerate(code):
        draw.text(
            (14 + i * 38 + random.randint(-3, 3), 8 + random.randint(-5, 5)),
            ch, font=font,
            fill=(random.randrange(20, 90), random.randrange(30, 95),
                  random.randrange(90, 160)),
        )

    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return buf.getvalue()


def _local_challenge() -> CaptchaChallenge:
    code = ''.join(secrets.choice(_ALPHABET) for _ in range(CAPTCHA_LENGTH))
    return CaptchaChallenge(
        challenge_id=secrets.token_hex(12),
        image_bytes=generate_image(code),
        answer=code,
        source='local',
        created_ts=time.time(),
    )


def issue_challenge(backend_url: Optional[str] = None) -> CaptchaChallenge:
    """签发一次挑战。

    api 模式传 backend_url → 向后端 /captcha/issue 要 challenge_id + code，
    图片用本模块的 `generate_image(code)` 画（绘图代码只此一份，后端不装 Pillow）。
    这里拿到的 code **仅用于渲染图片**，不作为校验凭据：answer 保持 None，
    /bind 与 /login 由后端按 challenge_id 查自己存的答案并消费。
    其余模式本地生成并存答案。后端不可达时降级本地，保证弹窗始终可用。
    """
    if backend_url:
        try:
            import requests
            url = f"{backend_url.rstrip('/')}/api/account/captcha/issue"
            resp = requests.post(url, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                cid, code = data.get('challenge_id'), data.get('code')
                if cid and code:
                    return CaptchaChallenge(
                        challenge_id=cid,
                        image_bytes=generate_image(code),
                        answer=None,
                        source='api',
                        created_ts=time.time(),
                    )
        except Exception:
            pass
    return _local_challenge()


def verify_local(challenge: Optional[CaptchaChallenge], user_input: str) -> Tuple[bool, str]:
    """local / supabase 模式的本地校验；api 模式不走这里（后端校验）。"""
    if challenge is None:
        return False, '验证码已失效，请点「换一张」重新获取'
    if challenge.expired:
        return False, '验证码已过期，请点「换一张」重新获取'
    if not (user_input or '').strip():
        return False, '请输入图片验证码'
    if challenge.answer is None:
        return False, '验证码状态异常，请点「换一张」重新获取'
    if (user_input or '').strip().upper() != challenge.answer.upper():
        return False, '图片验证码不正确'
    return True, ''


def captcha_payload(challenge: Optional[CaptchaChallenge], user_input: str) -> dict:
    """提交给 account_manager（进而给 /bind、/login）的验证码字段。

    只有 api 模式需要透传：后端按 challenge_id 找答案并消费。
    local/supabase 模式已在前端判过，返回空 dict，后端/本地逻辑零感知。
    """
    if challenge is None or challenge.source != 'api':
        return {}
    return {'challenge_id': challenge.challenge_id,
            'captcha_code': (user_input or '').strip()}


# ==================== 短信适配层（本轮不接线）====================

class SmsProvider:
    """短信验证码适配器契约。

    后续接腾讯云 SMS / 阿里云 dysmsapi 时实现这两个方法即可，弹窗与后端接口
    不需要改结构。前置闸门：调用 send_code 之前必须先通过图片验证码校验，
    否则会变成短信轰炸接口。
    """
    name = 'base'

    def send_code(self, phone: str) -> Tuple[bool, str]:
        raise NotImplementedError

    def verify_code(self, phone: str, code: str) -> bool:
        raise NotImplementedError


class NullSmsProvider(SmsProvider):
    """未配置短信服务时的空实现；local 模式跳过短信也用它。"""
    name = 'null'

    def send_code(self, phone: str) -> Tuple[bool, str]:
        return False, '短信验证尚未启用'

    def verify_code(self, phone: str, code: str) -> bool:
        return False


_sms_provider: Optional[SmsProvider] = None


def get_sms_provider() -> SmsProvider:
    """短信适配器入口。本轮恒返回 NullSmsProvider。

    将来配置好服务商资质后，在这里读取 config/secrets 返回对应实现；
    上层只需判断 provider.name != 'null' 决定是否渲染短信区。
    """
    global _sms_provider
    if _sms_provider is None:
        _sms_provider = NullSmsProvider()
    return _sms_provider
