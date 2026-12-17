import uuid
from functools import wraps
from flask import abort, current_app, session, redirect, url_for, flash, request, g
from flask_login import current_user
from cryptography.fernet import Fernet


def require_token(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        from app.services.auth_service import verify_patient_token
        # 1. Extraction: URL args, JSON body, or Form data
        token = request.args.get('token') or \
                (request.get_json().get('token') if request.is_json else None) or \
                request.form.get('token') or \
                kwargs.get('token')

        # 2. Reconciliation: Delegate to Auth Service
        # Service throws DomainError, automatically caught by app/errors.py
        appointment = verify_patient_token(token)

        # 3. Context Seam: Store for route usage
        g.current_appointment = appointment

        return f(*args, **kwargs)
    return decorated_function
def rate_limit(limit=5, window=60):
    """
    Minimal in-memory rate-limiting decorator.
    
    ponytail: This is a local in-memory throttler. It resets on app restart
    and is local to each server instance. 
    Upgrade path: If we scale or need persistence, replace with Flask-Limiter + Redis.
    """
    from flask import request, jsonify, current_app
    import time
    
    # Simple cache: {ip: [timestamp1, timestamp2, ...]}
    _cache = {}

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not current_app.config.get('RATELIMIT_ENABLED', True):
                return f(*args, **kwargs)
                
            now = time.time()
            ip = request.remote_addr
            
            # Clean up old entries for this IP
            if ip in _cache:
                _cache[ip] = [t for t in _cache[ip] if now - t < window]
            else:
                _cache[ip] = []
            
            # Check limit
            if len(_cache[ip]) >= limit:
                return jsonify({"status": "error", "message": "Too many requests. Please try again later."}), 429
            
            _cache[ip].append(now)
            return f(*args, **kwargs)
        return wrapper
    return decorator

def get_fernet() -> Fernet:
    """Retrieves the Fernet encryption instance initialized with the config key."""
    key = current_app.config['PHI_ENCRYPTION_KEY']
    return Fernet(key.encode() if isinstance(key, str) else key)

def encrypt_phi(plain_text: str) -> str:
    """Encrypts PHI fields to plain bytes, then decodes to a safe string representation."""
    if not plain_text:
        return ""
    f = get_fernet()
    return f.encrypt(plain_text.encode('utf-8')).decode('utf-8')

def decrypt_phi(encrypted_text: str) -> str:
    """Decrypts database-stored encrypted text back to human-readable UTF-8."""
    if not encrypted_text:
        return ""
    f = get_fernet()
    return f.decrypt(encrypted_text.encode('utf-8')).decode('utf-8')

def generate_secure_token() -> str:
    """Generates a cryptographically secure UUID4 token for stateless patient access."""
    return str(uuid.uuid4())

def require_role(allowed_roles):
    """
    Decorator to restrict access to authenticated staff roles with zero permission bleeding.
    allowed_roles can be a single role string or a list of role strings.
    """
    if isinstance(allowed_roles, str):
        allowed_roles = [allowed_roles]

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("You must be logged in to access this page.", "error")
                return redirect(url_for('auth.login'))
            
            # Explicitly enforce zero permission bleeding
            if current_user.role not in allowed_roles:
                # Systemic security audit log trigger (mock/actual)
                current_app.logger.warning(
                    f"SECURITY ALERT: Unauthorized access attempt by user {current_user.id} "
                    f"with role {current_user.role} to resource {f.__name__} requiring {allowed_roles}."
                )
                abort(403) # Forbidden
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def _format_inline_markdown(line: str) -> str:
    """Apply bold (**text**) and italic (*text*) formatting to already-escaped text."""
    import re
    line = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', line)
    line = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'<em>\1</em>', line)
    return line


def render_clinical_notes_html(text: str):
    """
    Safely render Markdown-formatted clinical notes into HTML.
    Raw HTML is escaped via markupsafe.escape first to prevent XSS.
    Supports #, ##, ### headings, **bold**, *italic*, -/* bullets, 1. numbered lists, and line breaks.
    """
    import re
    from markupsafe import Markup, escape

    if not text or not str(text).strip():
        return Markup("")

    normalized = str(text).replace('\r\n', '\n').replace('\r', '\n')
    escaped = str(escape(normalized))

    out = []
    paragraph_lines = []
    in_ul = False
    in_ol = False

    def flush_paragraph():
        if paragraph_lines:
            joined = '<br>'.join(_format_inline_markdown(l) for l in paragraph_lines)
            out.append(f'<p class="cn-p">{joined}</p>')
            paragraph_lines.clear()

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append('</ul>')
            in_ul = False
        if in_ol:
            out.append('</ol>')
            in_ol = False

    for raw_line in escaped.split('\n'):
        stripped = raw_line.strip()
        if not stripped:
            flush_paragraph()
            close_lists()
            continue

        h_match = re.match(r'^(#{1,3})\s+(.+)$', stripped)
        if h_match:
            flush_paragraph()
            close_lists()
            level = len(h_match.group(1))
            tag = f'h{level + 1}'
            out.append(f'<{tag} class="cn-h{level}">{_format_inline_markdown(h_match.group(2))}</{tag}>')
            continue

        ul_match = re.match(r'^[-*]\s+(.+)$', stripped)
        if ul_match:
            flush_paragraph()
            if in_ol:
                out.append('</ol>')
                in_ol = False
            if not in_ul:
                out.append('<ul class="cn-ul">')
                in_ul = True
            out.append(f'<li>{_format_inline_markdown(ul_match.group(1))}</li>')
            continue

        ol_match = re.match(r'^\d+\.\s+(.+)$', stripped)
        if ol_match:
            flush_paragraph()
            if in_ul:
                out.append('</ul>')
                in_ul = False
            if not in_ol:
                out.append('<ol class="cn-ol">')
                in_ol = True
            out.append(f'<li>{_format_inline_markdown(ol_match.group(1))}</li>')
            continue

        close_lists()
        paragraph_lines.append(stripped)

    flush_paragraph()
    close_lists()
    return Markup('\n'.join(out))
