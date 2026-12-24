# -*- coding: utf-8 -*-
"""
共享侧边栏组件（T03）
从 app.py 提取：用户信息 / 账号绑定·登录 / 宣传图 / 反馈入口 / 版本信息。
所有页面共享，由各页面函数在入口调用 render_sidebar()。
"""
import logging
from pathlib import Path

import streamlit as st

from state import app_state
from ui_theme import title_style, FONT_VAR_APP_TITLE

logger = logging.getLogger('WordStyle')
_NAVIGATION_PAGES = {}


def configure_navigation_pages(pages):
    """保存主入口创建的页面对象，供侧栏导航链接使用。"""
    global _NAVIGATION_PAGES
    _NAVIGATION_PAGES = pages


def _render_feature_menu(active_page: str = "conversion"):
    """在额度信息之后渲染侧栏页面导航。"""
    page_options = (
        ("conversion", "📄 文档转换"),
        ("toolbox", "🛠️ 工具箱"),
        ("tone_config", "⚙️ 祈使语气配置"),
        ("comments", "💬 技术支持"),
    )
    page_keys = [key for key, _ in page_options]
    labels = {key: label for key, label in page_options}
    if active_page not in page_keys:
        active_page = page_keys[0]

    st.markdown(
        """
        <div class="sidebar-section-divider"></div>
        <div class="sidebar-section-title">
            <span class="sidebar-section-mark"></span>
            <span>功能菜单</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.radio(
        "功能菜单",
        page_keys,
        index=page_keys.index(active_page),
        format_func=lambda page_key: labels[page_key],
        key="sidebar_active_page",
        label_visibility="collapsed",
    )


@st.cache_resource
def _get_logo_base64():
    """读取侧边栏顶部品牌图标。"""
    import base64

    logo_path = Path("resource/logo.png")
    if logo_path.exists():
        return base64.b64encode(logo_path.read_bytes()).decode()
    return None


def render_top_nav(active_page: str = "conversion"):
    """保留兼容函数；推荐布局采用左侧导航，不再在顶部显示横向 Tab。"""
    return None


@st.cache_data(show_spinner=False)
def _read_ds_image_bytes(mtime: float, path_str: str):
    """读取赞赏码图片字节（以文件修改时间为缓存键，换图后自动失效）。"""
    return Path(path_str).read_bytes()


def _get_ds_image_bytes():
    """读取侧边栏赞赏码字节。

    缓存键包含文件修改时间，因此替换 resource/ds.jpg 后无需重启进程即可生效。
    """
    _ds_image_path = Path("resource/ds.jpg")
    if not _ds_image_path.exists():
        return None
    return _read_ds_image_bytes(_ds_image_path.stat().st_mtime, str(_ds_image_path))


# 绑定弹窗右侧的公众号二维码。
# 用 __file__ 定位而不是 cwd：云端（Streamlit Cloud / Render）启动目录不一定是项目根，
# 按 cwd 拼 "resource/gzh.png" 会偶发读不到图。
_GZH_IMAGE_PATH = Path(__file__).resolve().parent.parent / "resource" / "gzh.png"

# 绑定弹窗整体布局 CSS（2026-11-16 按用户示意图精确还原）：
#   - 弹窗卡片限宽 640px（示意图 620px；小屏自适应 92vw）——不加的话 large 档
#     在宽屏下几乎全宽，表单按钮被拉到 300px、二维码孤悬右侧；
#   - 两栏等高，右栏 0.5px 分割线（示意图同款）；
#   - 右栏图片居中、图片与文案间距收紧（Streamlit 默认行距 1rem，示意图是紧贴）。
# 用 st.container(key='bind_two_col' / 'bind_gzh') 的 .st-key-* 限定作用域，
# 卡片限宽选择器带 stDialog 前缀，且绑定/登录弹窗互斥，不会影响登录弹窗。
_BIND_DIALOG_CSS = (
    "<style>\n"
    '    [data-testid="stDialog"] > div:first-child {\n'
    "        width: min(640px, 92vw) !important;\n"
    "    }\n"
    '    [data-testid="stDialog"] section {\n'
    "        width: 100% !important;\n"
    "    }\n"
    '    [data-testid="stDialog"] > div:first-child {\n'
    "        justify-content: center;\n"
    "    }\n"
    '    [data-testid="stDialog"] h2 {\n'
    "        border-bottom: 1px solid rgba(0, 0, 0, 0.12);\n"
    "    }\n"
    # 只用「容器 → 布局包装 → 横向块」这条直接子级链定位外层两列，
    # 避免命中表单内部「确定/取消」按钮列（否则会在两个按钮之间多画一条竖线）。
    '    .st-key-bind_two_col > div > [data-testid="stHorizontalBlock"] {\n'
    "        align-items: stretch;\n"
    "    }\n"
    '    .st-key-bind_two_col > div > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {\n'
    "        border-left: 1px solid rgba(0, 0, 0, 0.12);\n"
    "        display: flex;\n"
    "        flex-direction: column;\n"
    "    }\n"
    # 二维码 + 文案作为一整组在右列里上下居中
    '    .st-key-bind_two_col > div > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child > [data-testid="stVerticalBlock"] {\n'
    "        flex: 1 1 auto;\n"
    "        justify-content: center;\n"
    "    }\n"
    # 二维码与文案整体水平居中（两者左边界对齐到同一中线）
    '    .st-key-bind_gzh {\n'
    "        align-items: center !important;\n"
    "    }\n"
    '    .st-key-bind_gzh [data-testid="stImage"] {\n'
    "        display: flex;\n"
    "        justify-content: center;\n"
    "    }\n"
    '    .st-key-bind_gzh [data-testid="stImage"] img {\n'
    "        border-radius: 8px;\n"
    "        border: 0.5px solid rgba(0, 0, 0, 0.12);\n"
    "    }\n"
    '    .st-key-bind_gzh [data-testid="stVerticalBlock"] {\n'
    "        row-gap: 8px !important;\n"
    "    }\n"
    "    .st-key-bind_gzh .bind-gzh-caption {\n"
    "        margin-top: 0;\n"
    "        text-align: center;\n"
    "        font-size: 12px;\n"
    "        line-height: 1.6;\n"
    "        color: #808495;\n"
    "    }\n"
    # Streamlit 给 markdown 容器加了 margin-bottom:-16px（用来吃掉段间距），
    # 两行文案因此被压缩成 22px、内容溢出，整组视觉重心偏下；这里归零。
    '    .st-key-bind_gzh [data-testid="stMarkdownContainer"] {\n'
    "        margin-bottom: 0 !important;\n"
    "    }\n"
    "</style>"
)


def _render_bind_gzh():
    """绑定弹窗右栏：公众号二维码 + 关注提示（纯展示，不参与表单）。"""
    with st.container(key="bind_gzh"):
        if _GZH_IMAGE_PATH.exists():
            st.image(str(_GZH_IMAGE_PATH), width=150)
        else:
            # 图片缺失不应让整个绑定流程不可用，降级为文字提示并留日志
            logger.warning(f"[BIND] 公众号二维码缺失: {_GZH_IMAGE_PATH}")
            st.caption("二维码加载失败")
        st.markdown(
            '<div class="bind-gzh-caption">关注后将第一时间获得<br>工具的改进情况</div>',
            unsafe_allow_html=True,
        )


# ==================== 图片验证码（2026-12-16）====================
# 用户拍板：绑定弹窗 + 登录弹窗都加；api 模式由后端签发 challenge 并在
# /bind、/login 校验，supabase/local 模式在 Streamlit 服务端本地判。
# 关键纪律：提交时**绝不重新签发**验证码，否则用户输入的码永远对不上；
# 只在「首次进入 / 点换一张 / 校验失败 / 弹窗关闭」这几个时机轮换。

def _captcha_state_key(prefix: str) -> str:
    return f'{prefix}_captcha_challenge'


def _captcha_error_key(prefix: str) -> str:
    return f'{prefix}_captcha_error'


def _current_captcha(prefix: str):
    """取当前弹窗的 challenge；缺失或过期才签发新的。"""
    from components.captcha import issue_challenge
    key = _captcha_state_key(prefix)
    ch = st.session_state.get(key)
    if ch is None or ch.expired:
        try:
            from config import DATA_SOURCE, BACKEND_URL
            backend_url = BACKEND_URL if DATA_SOURCE == 'api' else None
        except Exception:
            backend_url = None
        ch = issue_challenge(backend_url)
        st.session_state[key] = ch
    return ch


def _rotate_captcha(prefix: str):
    st.session_state.pop(_captcha_state_key(prefix), None)
    st.session_state.pop(f'{prefix}_captcha_input', None)


def _rerun_fragment_or_app(force_app: bool = False):
    """弹窗内刷新优先用 fragment rerun，避免 app rerun 叠加出两个弹窗。

    [2026-12-21] 用户实测：登录密码错误后验证码刷新，但连续两次提交后
    出现两个相同的登录框叠加，之后才能正常登录。根因是 `_fail_captcha` /
    「换一张」用 app-scope `st.rerun()`：dialog 本身是 fragment，在 fragment
    内触发 app rerun 会重新调用 dialog 函数，而旧 fragment 内容未清除 →
    两个弹窗叠加。改 fragment rerun 只重跑 dialog 自身，不会叠加。

    仅在 fragment rerun 上下文里 scope="fragment" 才合法；AppTest/首次执行
    会抛 StreamlitInvalidLayoutContextError，故加 try/except 兜底回退 app rerun。
    真正要关闭弹窗（成功 / 取消）必须用 app-scope（force_app=True），
    否则 dialog 函数仍被调用、弹窗关不掉。
    """
    if not force_app:
        try:
            st.rerun(scope="fragment")
            return
        except Exception:
            pass
    st.rerun()


def _render_captcha_row(prefix: str):
    """在 st.form 内渲染验证码图片 + 输入框，返回 (challenge, 用户输入)。

    [2026-12-21] 验证码清空由登录 form 的 `clear_on_submit=True` 保证（真机实测
    Streamlit 1.63 里 form 提交后 widget 值由前端持有，pop session_state 和动态
    key 都无法清空已填验证码）。这里保留固定 key，勿改成 challenge_id 动态 key ——
    实测动态 key 会让 clear_on_submit 清不掉（新 key 被前端按位置回填旧值）。
    """
    ch = _current_captcha(prefix)
    col_img, col_in = st.columns([1, 1])
    with col_img:
        st.image(ch.image_bytes, width=168)
    with col_in:
        user_input = st.text_input(
            "图片验证码", placeholder="输入图中字符",
            key=f'{prefix}_captcha_input', max_chars=8)
    return ch, user_input


def _pop_captcha_error(prefix: str):
    """轮换验证码会触发 rerun，错误提示必须过一次 session_state。"""
    msg = st.session_state.pop(_captcha_error_key(prefix), None)
    if msg:
        st.error(msg)


def _fail_captcha(prefix: str, msg: str):
    """验证码错 / 后端提交失败：轮换图片 + 保留提示 + 只重跑弹窗。

    [2026-12-21] 用 fragment rerun（带 app 兜底）而非 app-scope rerun：
    dialog 是 fragment，app rerun 会重新调用 dialog 函数、叠加出两个登录框。
    只在弹窗内刷新内容时用 fragment；关弹窗才用 app-scope（见 _clear_* + rerun）。
    """
    _rotate_captcha(prefix)
    st.session_state[_captcha_error_key(prefix)] = msg
    _rerun_fragment_or_app()


def _check_captcha_or_fail(prefix: str, ch, user_input) -> dict:
    """本地模式立即校验；api 模式返回透传字段，交给后端校验。

    返回 captcha_payload（api 模式有值，本地模式为空 dict）。
    校验不通过时会轮换验证码并 rerun，调用方后续代码不会执行。
    """
    from components.captcha import verify_local, captcha_payload
    payload = captcha_payload(ch, user_input)
    if not payload:
        ok, err = verify_local(ch, user_input)
        if not ok:
            _fail_captcha(prefix, err)
    return payload


# [2026-12-24] 绑定表单提交的「待绑定」载荷，交给不渲染 form 的短路帧处理。
# 与 _LOGIN_PENDING_KEY 同因：dialog 是 fragment，内容跨 rerun additive
# （dialog_decorator.py:185）。登录弹窗的真机逐帧取证见 _render_login_dialog 开头注释，
# 绑定弹窗成功路径此前仍是旧写法（渲染 form 的帧里 app-scope rerun），属同型风险。
_BIND_PENDING_KEY = '_bind_submit_pending'


def _clear_bind_dialog():
    """关闭绑定弹窗并清空输入。

    只置标志位、不在这里 rerun：它同时被「取消」按钮和「弹窗外点击/ESC 关闭」
    两条路径调用，rerun 由调用方决定。
    """
    st.session_state.show_bind_dialog = False
    for k in ('bind_username_input', 'bind_password_input', 'bind_password2_input'):
        st.session_state.pop(k, None)
    _rotate_captcha('bind')
    st.session_state.pop(_captcha_error_key('bind'), None)
    st.session_state.pop(_BIND_PENDING_KEY, None)


@st.dialog("🔗 绑定账号", width="large", on_dismiss=_clear_bind_dialog)
def _render_bind_dialog(device_fingerprint):
    """绑定账号弹窗（dialog = fragment，内部交互不牵动主界面）。

    [2026-10-27] 用户反馈的三个问题，根因都是"用 expander 塞在侧边栏里"：
      1. 面板出现在「功能菜单」**下方**而不是按钮下方 —— 因为这段代码渲染在
         `_render_feature_menu()` 之后，位置由代码顺序决定，不在按钮下面；
      2. 侧边栏只有 ~250px，两个提交按钮各占一半，「✅ 确定」被省略成「…」；
      3. expander 里的控件属于主脚本，任何交互都整页重跑，右侧主界面
         （文档转换页带上传/进度条）跟着反复刷新。
    st.dialog 一次解决三条：居中弹窗、宽度充足、且 dialog 本身就是 fragment
    —— 弹窗内输入/提交只重跑弹窗自己，右侧主界面不动。
    """
    from account_manager import create_account_manager

    # [2026-12-24] 「短路帧」（与 _render_login_dialog 同方案，2026-12-22 已真机验证）：
    # 提交时只存载荷并 fragment rerun，清掉旧 form delta；下一帧在**不渲染 form**
    # 的前提下完成绑定，再 app rerun 关闭弹窗，避免 additive 叠加出双框/双 form。
    # 失败则同帧继续渲染表单 + 错误提示，不多触发一轮 rerun。
    pending = st.session_state.pop(_BIND_PENDING_KEY, None)
    if pending is not None:
        mgr = create_account_manager()
        success, msg = mgr.bind_account(
            device_fingerprint, pending['username'], pending['password'],
            captcha=pending.get('captcha'))
        if success:
            st.session_state.logged_in_username = pending['username'].strip()
            st.session_state.logged_in_user_id = app_state.get_user_id()
            st.session_state.sidebar_user_data = None
            _remember_login(device_fingerprint, app_state.get_user_id(),
                            pending['username'].strip())
            _clear_bind_dialog()
            st.session_state['auth_success_msg'] = msg + " 已自动登录。"
            st.rerun()          # 本帧无 form delta，app rerun 直接关闭弹窗
        else:
            # challenge 已被后端消费，必须换一张新图（含用户名重复等失败）；
            # 提示与表单同帧渲染，缩小「空框且无反馈」窗口。
            _rotate_captcha('bind')
            st.session_state[_captcha_error_key('bind')] = msg

    st.markdown(_BIND_DIALOG_CSS, unsafe_allow_html=True)
    _pop_captcha_error('bind')

    with st.container(key="bind_two_col"):
        col_form, col_qr = st.columns([1.5, 1], gap="large")

        with col_form:
            st.markdown("将当前设备与一个易记的用户名绑定，方便以后跨设备登录。")
            with st.form("bind_account_form"):
                bind_username = st.text_input(
                    "设置用户名",
                    placeholder="字母、数字或中文，不区分大小写",
                    key="bind_username_input"
                )
                bind_password = st.text_input(
                    "设置密码",
                    type="password",
                    placeholder="设置登录密码",
                    key="bind_password_input"
                )
                bind_password2 = st.text_input(
                    "确认密码",
                    type="password",
                    placeholder="再次输入密码",
                    key="bind_password2_input"
                )

                bind_captcha, bind_captcha_input = _render_captcha_row('bind')

                col_b1, col_b2, col_b3 = st.columns(3)
                with col_b1:
                    submitted_bind = st.form_submit_button(
                        "✅ 确定", use_container_width=True, type="primary")
                with col_b2:
                    refreshed_bind = st.form_submit_button(
                        "🔄 换一张", use_container_width=True)
                with col_b3:
                    cancelled_bind = st.form_submit_button("取消", use_container_width=True)

        # 右栏：公众号二维码（关注入口），与表单并列展示，不参与提交
        with col_qr:
            _render_bind_gzh()

    if refreshed_bind:
        _rotate_captcha('bind')
        _rerun_fragment_or_app()   # 只刷新弹窗，避免叠加两个绑定框

    if cancelled_bind:
        _clear_bind_dialog()
        st.rerun()          # 必须全量 rerun：不调用 dialog 才会真正关掉弹窗

    if submitted_bind:
        # 先校验图片验证码：本地模式在此判，api 模式把 challenge 交给后端判。
        # 失败会轮换验证码并 rerun，下面的分支不会执行。
        captcha = _check_captcha_or_fail('bind', bind_captcha, bind_captcha_input)
        if bind_password != bind_password2:
            st.error("两次输入的密码不一致")
        elif not bind_username or not bind_password:
            st.error("用户名和密码不能为空")
        else:
            # [2026-12-24] 不在渲染 form 的这次 run 里绑定并 app rerun（会叠加双框，
            # 原因见函数开头短路帧注释）。载荷交给短路帧：先 fragment rerun
            # 清掉旧 form delta，再在不渲染 form 的帧里绑定、关闭弹窗。
            # 成功消息仍由 dialog 外的 render_sidebar 弹 toast（同登录弹窗）。
            st.session_state[_BIND_PENDING_KEY] = {
                'username': bind_username,
                'password': bind_password,
                'captcha': captcha,
            }
            _rerun_fragment_or_app()


def _remember_login(device_fp: str, user_id: str, username: str):
    """[2026-11-20] 登录 / 绑定成功后把登录态写到服务端（7 天滑动续期）。

    失败只降级为「本次会话仍已登录」，绝不阻断登录主流程。
    """
    try:
        from account_manager import create_account_manager
        create_account_manager().save_login_session(device_fp, user_id, username)
    except Exception as e:
        logger.warning(f"[LOGIN] 登录态写入跳过: {e}")


def _forget_login(device_fp: str):
    """[2026-11-20] 退出登录 / 解绑时清除服务端登录态。

    必须清：否则刷新页面（新会话）会把刚退出的账号又自动登回去。
    """
    try:
        from account_manager import create_account_manager
        create_account_manager().clear_login_session(device_fp)
    except Exception as e:
        logger.warning(f"[LOGIN] 登录态清除跳过: {e}")


# [2026-12-22] 登录表单提交的「待登录」载荷，交给不渲染 form 的短路帧处理。
_LOGIN_PENDING_KEY = '_login_submit_pending'


def _apply_login_success(device_fingerprint: str, username: str, user_id: str):
    """登录成功后统一写入登录态（提交帧与短路帧共用）。"""
    st.session_state.logged_in_username = username.strip()
    st.session_state.logged_in_user_id = user_id
    app_state.set_user_id(user_id)
    st.session_state.sidebar_user_data = None
    _remember_login(device_fingerprint, user_id, username.strip())


def _clear_login_dialog():
    """关闭登录弹窗并清空输入（理由同 _clear_bind_dialog）。"""
    st.session_state.show_login_dialog = False
    for k in ('login_username_input', 'login_password_input'):
        st.session_state.pop(k, None)
    _rotate_captcha('login')
    st.session_state.pop(_captcha_error_key('login'), None)
    st.session_state.pop(_LOGIN_PENDING_KEY, None)


@st.dialog("🔑 账号登录", on_dismiss=_clear_login_dialog)
def _render_login_dialog(device_fingerprint):
    """账号登录弹窗。

    [2026-10-27] 与绑定账号同步改为弹窗：两者原本是同一套 expander 写法，
    同一个「按钮文字被挤断 + 整页重跑」的毛病。只改一个会让两个按钮行为不一致。
    """
    from account_manager import create_account_manager

    # [2026-12-22] 「短路帧」：登录动作不在渲染 form 的那次 run 里执行。
    # 真机逐帧取证（temp/_probe_8501_successpath_frames.py）结论：
    # dialog 是 fragment，内容跨 rerun additive（dialog_decorator.py:185）。
    # 成功路径用 app-scope st.rerun() 时，本次 run 挂载的 form 会与上一轮残留
    # 的 form 叠加 → 提交后约 0.75~1.5s 出现 stForm=2 且两张同 challenge
    # 验证码图（正是用户截图），约 5s 后 app rerun 到达才关闭。失败路径走
    # fragment rerun 会清旧 delta，所以始终单框。st.empty() 占位容器与
    # _form_holder.empty() 都挡不住这种跨 run 的 additive 叠加（已实测无效）。
    # 解法：提交时只把载荷存 session_state 并 fragment rerun（清旧 form delta），
    # 下一帧在**不渲染 form** 的前提下完成登录、再 app rerun 关闭弹窗。
    pending = st.session_state.pop(_LOGIN_PENDING_KEY, None)
    if pending is not None:
        mgr = create_account_manager()
        success, msg, user_id = mgr.login_account(
            pending['username'], pending['password'], captcha=pending.get('captcha'))
        if success and user_id:
            _apply_login_success(device_fingerprint, pending['username'], user_id)
            _clear_login_dialog()
            # 成功消息仍由 dialog 外的 render_sidebar 弹 toast（原因见下方注释）。
            st.session_state['auth_success_msg'] = msg
            st.rerun()          # 本帧无 form delta，app rerun 直接关闭弹窗
        else:
            # [2026-12-22] 失败提示与表单在**同一帧**渲染，不再多触发一轮
            # fragment rerun。用户反馈「先清空文本框、约 1 秒后才出错误提示」：
            # 清空是 clear_on_submit 的前端立即行为，提示必须等后端登录校验；
            # 严格让提示先于清空做不到，但可把提示提前一轮（少一次 rerun），
            # 缩小「空框且无反馈」的窗口。这里只轮换 + 写提示，不 return，
            # 继续往下走 _pop_captcha_error() 与表单渲染。
            _rotate_captcha('login')
            st.session_state[_captcha_error_key('login')] = msg

    _pop_captcha_error('login')
    st.markdown("使用已绑定的用户名和密码登录。")
    # [2026-12-21] clear_on_submit：提交后清空用户名/密码/验证码全部输入框。
    # 真机实测 Streamlit 1.63 里 form 提交后 widget 值由前端持有，单靠
    # `_rotate_captcha` 的 pop session_state（及动态 key）都无法清空已填验证码 ——
    # 用户密码错误后验证码图刷新了、旧码还在，必须手动删。clear_on_submit 是
    # 唯一实测可靠的清空方式。提交时三值已读入变量，清空发生在下次 rerun，
    # 不影响本次校验。
    # [2026-12-21] dialog 内容由 @st.fragment 包装、挂在 event_dg 上，
    # delta 跨 rerun additive 累加（dialog_decorator.py:89-113 / :185）。
    # 实测现象：说明文字只有一份，但 form 容器被重复挂载成两份（用户截图）。
    # 用固定占位容器包住 form，保证每次 dialog 重跑是「覆盖」而非「追加」。
    _form_holder = st.empty()
    with _form_holder.container():
        with st.form("login_account_form", clear_on_submit=True):
            login_username = st.text_input(
                "用户名",
                placeholder="输入已绑定的用户名",
                key="login_username_input"
            )
            login_password = st.text_input(
                "密码",
                type="password",
                placeholder="输入登录密码",
                key="login_password_input"
            )

            login_captcha, login_captcha_input = _render_captcha_row('login')

            col_l1, col_l2, col_l3 = st.columns(3)
            with col_l1:
                submitted_login = st.form_submit_button(
                    "✅ 登录", use_container_width=True, type="primary")
            with col_l2:
                refreshed_login = st.form_submit_button(
                    "🔄 换一张", use_container_width=True)
            with col_l3:
                cancelled_login = st.form_submit_button("取消", use_container_width=True)

    if refreshed_login:
        _rotate_captcha('login')
        _rerun_fragment_or_app()   # 只刷新弹窗，避免叠加两个登录框

    if cancelled_login:
        _clear_login_dialog()
        st.rerun()

    if submitted_login:
        captcha = _check_captcha_or_fail('login', login_captcha, login_captcha_input)
        if not login_username or not login_password:
            st.error("用户名和密码不能为空")
        else:
            # [2026-12-22] 不在渲染 form 的这次 run 里登录并 app rerun（会叠加双框，
            # 原因见函数开头短路帧注释）。把载荷交给短路帧：先 fragment rerun
            # 清掉旧 form delta，再在不渲染 form 的帧里登录、关闭弹窗。
            # 成功消息仍由 dialog 外的 render_sidebar 弹 toast：dialog 内 st.success
            # 会随 app-scope rerun 与表单一起残留，dialog 内 st.toast 的 fragment
            # delta 会被 app rerun 清掉（真机实测不显示）；st.toast 是
            # has_one_shot_effect 的一次性浮层、不产生布局容器，不会破坏
            # ui_theme.py:132 的「页面标题必须紧跟 render_sidebar()」偏移标定。
            st.session_state[_LOGIN_PENDING_KEY] = {
                'username': login_username,
                'password': login_password,
                'captcha': captcha,
            }
            _rerun_fragment_or_app()


def render_sidebar(active_page: str = "conversion"):
    """渲染共享侧边栏内容（用户信息 / 账号 / 功能导航 / 宣传图 / 反馈 / 版本）"""
    from config import APP_VERSION

    # [2026-12-21] 登录/绑定成功提示在 dialog 外弹出（原因见 _render_login_dialog）。
    # pop 保证只显示一次；st.toast 是一次性浮层、不产生布局容器，
    # 不会影响 ui_theme.py 依赖的「页面标题紧跟 render_sidebar()」偏移量。
    _auth_msg = st.session_state.pop('auth_success_msg', None)
    if _auth_msg:
        st.toast(_auth_msg)

    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #eef4ff 0%, #f8fafc 48%, #f8fafc 100%);
            border-right: 1px solid #dbe5f2;
            width: 286px !important;
            min-width: 286px !important;
        }
        div[data-testid="stSidebarContent"] {
            padding: 0.8rem 0.85rem 1.2rem;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] {
            margin: 0.18rem 0;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] {
            gap: 0.8rem !important;
        }
        [data-testid="stSidebar"] [data-testid="stRadio"] [role="radio"] {
            padding: 0.55rem 0.65rem !important;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] > a {
            display: flex;
            align-items: center;
            justify-content: flex-start;
            width: 100%;
            border-radius: 12px;
            background: rgba(255,255,255,0.62);
            border: 1px solid rgba(148,163,184,0.22);
            color: #334155;
            font-size: var(--ws-font-nav, 0.98rem);
            font-weight: 500;
            padding: 0.7rem 0.8rem;
            text-decoration: none;
            box-shadow: none;
            margin: 0;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] > a:hover {
            background: #ffffff;
            border-color: #93c5fd;
            color: #1d4ed8;
            transform: translateX(2px);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[href*="app.py"] {
            background: rgba(255,255,255,0.82);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[href*="toolbox.py"] {
            background: rgba(255,255,255,0.82);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[href*="tone_config.py"] {
            background: rgba(255,255,255,0.82);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[href*="comments.py"] {
            background: rgba(255,255,255,0.82);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[href*="app.py"][href*="app.py"] {
            background: linear-gradient(135deg, #dbeafe, #eff6ff);
            border: 1px solid #93c5fd;
            color: #1d4ed8;
            font-weight: 600;
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[href*="toolbox.py"] {
            background: rgba(255,255,255,0.52);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[href*="tone_config.py"] {
            background: rgba(255,255,255,0.52);
        }
        [data-testid="stSidebar"] [data-testid="stPageLink"] a[href*="comments.py"] {
            background: rgba(255,255,255,0.52);
        }
        [data-testid="stSidebar"] .user-card {
            background: rgba(255,255,255,0.78);
            border: 1px solid #dbe5f2;
            border-radius: 14px;
            padding: 0.8rem 0.9rem;
            margin: 0.6rem 0 1rem;
        }
        [data-testid="stSidebar"] .kpi-box {
            background: rgba(255,255,255,0.6);
            border: 1px solid #dbe5f2;
            border-radius: 10px;
            padding: 0.55rem 0.7rem;
            margin: 0.4rem 0;
        }
        [data-testid="stSidebar"] .mini-btn {
            background: rgba(255,255,255,0.86);
            border: 1px solid #dbe5f2;
            border-radius: 10px;
            padding: 0.45rem 0.6rem;
            text-align: center;
            font-size: var(--ws-font-mini, 0.88rem);
            color: #334155;
            margin: 0.2rem 0.2rem 0 0;
        }
        [data-testid="stSidebar"] button {
            white-space: nowrap;
        }
        [data-testid="stSidebar"] [data-testid="stMetricValue"] {
            font-size: var(--ws-font-kpi-value, 1.25rem);
        }
        [data-testid="stSidebar"] .sidebar-kpi-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.5rem;
            margin: 0.65rem 0 0.9rem;
        }
        [data-testid="stSidebar"] .sidebar-kpi {
            min-width: 0;
            padding: 0.65rem 0.7rem;
            background: rgba(255, 255, 255, 0.72);
            border: 1px solid #dbe5f2;
            border-radius: 10px;
        }
        [data-testid="stSidebar"] .sidebar-kpi-label {
            color: #64748b;
            font-size: var(--ws-font-kpi-label, 0.72rem);
            line-height: 1.25;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        [data-testid="stSidebar"] .sidebar-kpi-value {
            color: #172b4d;
            font-size: var(--ws-font-kpi-value, 1.25rem);
            font-weight: 700;
            line-height: 1.2;
            margin-top: 0.2rem;
        }
        [data-testid="stSidebar"] .sidebar-section-divider {
            height: 1px;
            margin: 0.35rem 0 0.9rem;
            background: linear-gradient(90deg, #bfdbfe 0%, #dbe5f2 65%, transparent 100%);
        }
        [data-testid="stSidebar"] .sidebar-section-title {
            display: flex;
            align-items: center;
            gap: 0.45rem;
            margin: 0 0 0.55rem 0.1rem;
            color: #334155;
            font-size: var(--ws-font-mini-title, 0.95rem);
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }
        [data-testid="stSidebar"] .sidebar-section-mark {
            width: 4px;
            height: 15px;
            border-radius: 999px;
            background: #2563eb;
        }
        [data-testid="stAppViewContainer"] { background: transparent; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        logo_b64 = _get_logo_base64()
        if logo_b64:
            st.markdown(
                f'''<div style="display:flex;align-items:center;gap:8px;margin:0 0 0.8rem 0;">
                <img src="data:image/png;base64,{logo_b64}" style="height:2.2rem;width:auto;">
                <span style="{title_style(FONT_VAR_APP_TITLE)}white-space:nowrap;">标书编写神器</span>
                </div>''',
                unsafe_allow_html=True,
            )

        _logged_in_name = st.session_state.get('logged_in_username', None)
        _user_label = _logged_in_name or "游客"
        st.markdown('<div class="user-card">', unsafe_allow_html=True)
        st.markdown(f"<div style='display:flex;align-items:center;gap:10px;font-size:var(--ws-font-nav, 0.98rem);font-weight:700;color:#1f2937;'><span style='display:inline-flex;width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,#4f46e5,#8b5cf6);color:white;align-items:center;justify-content:center;font-size:0.9rem;'>U</span> {_user_label}</div>", unsafe_allow_html=True)
        st.caption(f"用户ID: {app_state.get_user_id()[:12]}...")
        st.markdown('</div>', unsafe_allow_html=True)

        if st.session_state.get('user_init_failed', False):
            st.error("❌ 获取用户ID失败")
            st.caption("用户服务暂时不可用，请稍后刷新页面重试")

        # ==================== 账号绑定 / 登录按钮 ====================
        from account_manager import create_account_manager

        _device_fp = st.session_state.get('device_fingerprint', '')
        _logged_in_user = st.session_state.get('logged_in_username', None)

        if _logged_in_user:
            if st.session_state.get('show_unbind_confirm', False):
                st.warning("确定要解绑账号吗？解绑后用户名和密码将被清除，恢复设备指纹身份。")
                col_ub1, col_ub2 = st.columns(2)
                with col_ub1:
                    if st.button("确认解绑", key="confirm_unbind_btn", use_container_width=True):
                        mgr = create_account_manager()
                        success, msg = mgr.unbind_account(_device_fp)
                        if success:
                            st.session_state.logged_in_username = None
                            st.session_state.logged_in_user_id = None
                            st.session_state.sidebar_user_data = None
                            st.session_state.show_unbind_confirm = False
                            _forget_login(_device_fp)
                            st.success(msg + " 已恢复设备指纹身份。")
                            st.rerun()
                        else:
                            st.error(msg)
                with col_ub2:
                    if st.button("取消", key="cancel_unbind_btn", use_container_width=True):
                        st.session_state.show_unbind_confirm = False
                        st.rerun()
            else:
                # [2026-11-23] 两个账号操作按钮并排（与未登录时「绑定账号 / 账号登录」一致）
                col_act1, col_act2 = st.columns(2)
                with col_act1:
                    if st.button("解绑用户", key="unbind_account_btn", use_container_width=True):
                        st.session_state.show_unbind_confirm = True
                        st.rerun()
                with col_act2:
                    if st.button("退出登录", key="logout_btn", use_container_width=True):
                        st.session_state.logged_in_username = None
                        st.session_state.logged_in_user_id = None
                        st.session_state.sidebar_user_data = None
                        _forget_login(_device_fp)
                        st.rerun()
        else:
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("绑定账号", key="bind_account_btn", use_container_width=True):
                    st.session_state.show_bind_dialog = True
                    st.session_state.show_login_dialog = False
            with col_b:
                if st.button("账号登录", key="login_account_btn", use_container_width=True):
                    st.session_state.show_login_dialog = True
                    st.session_state.show_bind_dialog = False

        if st.session_state.get('show_login_dialog', False):
            _render_login_dialog(_device_fp)

        # 用户数据加载（复用 app.py 入口统一初始化的会话缓存）
        if not st.session_state.get('user_init_failed', False):
            from data_manager import load_user_data
            user_data = st.session_state.get('user_data')
            if user_data is None:
                user_data = load_user_data(app_state.get_user_id())
                st.session_state.user_data = user_data
            st.session_state.sidebar_user_data = user_data
        else:
            user_data = {
                'user_id': app_state.get_user_id(),
                'balance': 0.0,
                'paragraphs_remaining': 0,
                'total_paragraphs_used': 0,
                'total_converted': 0,
                'is_active': False,
                'created_at': '',
                'last_login': '',
            }
            logger.warning("[WARN] 用户初始化失败，使用本地默认数据（额度=0）")

        if user_data is None:
            logger.warning(f"[WARN] 用户数据加载失败: {app_state.get_user_id()}，尝试重新初始化")
            try:
                device_fingerprint = st.session_state.get('device_fingerprint', '')
                if device_fingerprint:
                    from data_manager import get_or_create_user_by_device
                    user_data = get_or_create_user_by_device(device_fingerprint)
                    app_state.set_user_id(user_data['user_id'])
                    logger.info(f"[OK] 重新初始化用户成功: {app_state.get_user_id()}")
                else:
                    user_data = {
                        'user_id': app_state.get_user_id(),
                        'balance': 0.0,
                        'paragraphs_remaining': 0,
                        'total_paragraphs_used': 0,
                        'total_converted': 0,
                        'is_active': False,
                        'created_at': '',
                        'last_login': '',
                        'conversion_history': [],
                    }
                    logger.warning("[WARN] 使用临时用户数据")
            except Exception as e:
                logger.error(f"[ERROR] 重新初始化用户失败: {e}")
                user_data = {
                    'user_id': app_state.get_user_id(),
                    'balance': 0.0,
                    'paragraphs_remaining': 0,
                    'total_paragraphs_used': 0,
                    'total_converted': 0,
                    'is_active': False,
                    'created_at': '',
                    'last_login': '',
                    'conversion_history': [],
                }

        st.markdown(
            f"""
            <div class="sidebar-kpi-grid">
                <div class="sidebar-kpi">
                    <div class="sidebar-kpi-label">剩余段落数</div>
                    <div class="sidebar-kpi-value">{user_data['paragraphs_remaining']:,}</div>
                </div>
                <div class="sidebar-kpi">
                    <div class="sidebar-kpi-label">累计转换文档</div>
                    <div class="sidebar-kpi-value">{user_data['total_converted']:,}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        _render_feature_menu(active_page)

        # ==================== 绑定账号弹窗 ====================
        # [2026-10-27] 由「功能菜单下方的 expander」改为居中弹窗，理由见
        # _render_bind_dialog 的 docstring。dialog 从 within-sidebar 调用是官方
        # 支持用法（源码注释：it lives outside of the normal Streamlit UI flow）。
        if st.session_state.get('show_bind_dialog', False):
            _render_bind_dialog(_device_fp)

        st.markdown("---")

        # 提示文字（居中，位于赞赏码上方）
        # 注意：必须写在同一段 markdown 里，拆成多个 st.markdown 时
        # <div> 会在各自的渲染块内闭合，无法包裹文字，居中会失效。
        st.markdown(
            '<p style="text-align:center;margin:0 0 0.7rem 0;'
            'font-size:var(--ws-font-body, 1rem);font-weight:650;'
            'color:#262730;line-height:1.4;">更好的体验，需要你的支持！</p>',
            unsafe_allow_html=True,
        )

        # 宣传图 / 赞赏码
        try:
            _ds_image_bytes = _get_ds_image_bytes()
            if _ds_image_bytes:
                st.image(_ds_image_bytes, use_container_width=True)
        except Exception as e:
            logger.warning(f"加载ds.jpg失败: {e}")

        # 赞赏文案（居中，位于赞赏码下方）
        st.markdown(
            '<p style="text-align:center;margin:0.7rem 0 0 0;'
            'font-size:var(--ws-font-body, 1rem);font-weight:650;'
            'color:#262730;line-height:1.4;">开发不易，分享有心，赞赏有你！</p>',
            unsafe_allow_html=True,
        )

        st.markdown("---")

        # 需求提交入口
        from components.dialogs.feedback import show_feedback_dialog
        if st.button("💡 提交需求/反馈", use_container_width=True, key="feedback_btn"):
            show_feedback_dialog()

        # 版本号和版权信息
        col1, col2, col3 = st.columns([1, 6, 1])
        with col2:
            st.markdown('<div style="text-align: center; white-space: nowrap;">', unsafe_allow_html=True)
            st.markdown(
                f'<p style="text-align: center; margin: 0.5rem 0 0 0; color: #666; font-size: var(--ws-font-footer, 0.875rem);">标书编写神器{APP_VERSION}</p>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<p style="text-align: center; margin: 0.25rem 0 0 0; color: #666; font-size: var(--ws-font-small, 0.75rem); white-space: nowrap;">© 2026 标书编写工具 保留所有权利</p>',
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
