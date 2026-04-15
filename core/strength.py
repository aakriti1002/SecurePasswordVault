"""
core/strength.py — Password strength checker + vault-wide strength report.
"""
import string, re
from datetime import datetime

COMMON_PASSWORDS = {
    'password','123456','password123','admin','letmein','qwerty',
    'abc123','monkey','master','welcome','login','pass','test',
    '111111','dragon','iloveyou','sunshine','princess','123123',
}

def check(password: str) -> dict:
    """
    Returns:
        score   : 0–100
        label   : 'Very Weak' | 'Weak' | 'Fair' | 'Strong' | 'Very Strong'
        color_key: key into theme dict ('weak'/'medium'/'strong')
        bar_pct : 0.0–1.0 for UI progress bar
        tips    : list of improvement suggestions
        badges  : list of short trait strings shown in UI
    """
    score = 0
    tips, badges = [], []
    pw = password

    # --- Length ---
    n = len(pw)
    if   n >= 20: score += 30; badges.append('20+ chars')
    elif n >= 16: score += 25; badges.append('16+ chars')
    elif n >= 12: score += 18; badges.append('12+ chars')
    elif n >=  8: score += 10; badges.append('8+ chars')
    else:         tips.append('Use at least 8 characters')

    # --- Character variety ---
    has_lower  = bool(re.search(r'[a-z]', pw))
    has_upper  = bool(re.search(r'[A-Z]', pw))
    has_digit  = bool(re.search(r'\d',    pw))
    has_symbol = bool(re.search(r'[^a-zA-Z0-9]', pw))

    if has_lower:  score += 10; badges.append('a-z')
    else:          tips.append('Add lowercase letters')
    if has_upper:  score += 15; badges.append('A-Z')
    else:          tips.append('Add uppercase letters')
    if has_digit:  score += 15; badges.append('0-9')
    else:          tips.append('Add numbers')
    if has_symbol: score += 20; badges.append('symbols')
    else:          tips.append('Add symbols (!@#$%)')

    # --- Variety bonus ---
    varieties = sum([has_lower, has_upper, has_digit, has_symbol])
    if varieties == 4: score += 10; badges.append('all types')

    # --- Penalties ---
    if pw.lower() in COMMON_PASSWORDS:
        score = min(score, 15)
        tips.insert(0, 'This is a very common password — change it!')
    if re.search(r'(.)\1{2,}', pw):
        score = max(0, score - 10)
        tips.append('Avoid repeating characters (aaa, 111)')
    if re.search(r'(012|123|234|345|456|567|678|789|890|abc|bcd|cde|qwe|wer|ert)', pw.lower()):
        score = max(0, score - 8)
        tips.append('Avoid sequential patterns (123, abc)')

    score = min(score, 100)

    if   score >= 80: label, ck = 'Very Strong', 'strong'
    elif score >= 60: label, ck = 'Strong',      'strong'
    elif score >= 40: label, ck = 'Fair',         'medium'
    elif score >= 20: label, ck = 'Weak',         'weak'
    else:             label, ck = 'Very Weak',    'weak'

    return {
        'score':     score,
        'label':     label,
        'color_key': ck,
        'bar_pct':   score / 100,
        'tips':      tips,
        'badges':    badges,
    }


def generate_password(length=16, symbols=True, digits=True, upper=True) -> str:
    import secrets as _s
    chars = string.ascii_lowercase
    pool  = [_s.choice(string.ascii_lowercase)]
    if upper:   chars += string.ascii_uppercase; pool.append(_s.choice(string.ascii_uppercase))
    if digits:  chars += string.digits;          pool.append(_s.choice(string.digits))
    if symbols:
        sym = '!@#$%^&*()-_=+[]{}|;:,.<>?'
        chars += sym; pool.append(_s.choice(sym))
    pool += [_s.choice(chars) for _ in range(length - len(pool))]
    _s.SystemRandom().shuffle(pool)
    return ''.join(pool)


# ── Vault-wide strength report ───────────────────────────────────────────────────

def vault_health(entries: list) -> dict:
    """Analyse all entries and return a health summary."""
    if not entries:
        return {'total': 0, 'score': 100, 'strong': 0, 'fair': 0,
                'weak': [], 'reused': [], 'old': [], 'grade': 'A'}

    weak_sites, old_entries = [], []
    pw_map: dict[str, list] = {}
    strong = fair = 0

    now = datetime.now()
    for e in entries:
        pw = e.get('password_plain', e.get('password', ''))
        r  = check(pw)

        if   r['color_key'] == 'strong': strong += 1
        elif r['color_key'] == 'medium': fair   += 1
        else: weak_sites.append(e.get('site', '?'))

        # Age check
        try:
            created = datetime.fromisoformat(e.get('created_at', ''))
            days    = (now - created).days
            if days > 90:
                old_entries.append({'site': e['site'], 'days': days})
        except Exception:
            pass

        pw_map.setdefault(pw, []).append(e.get('site', '?'))

    reused = [s for sites in pw_map.values() if len(sites) > 1 for s in sites]
    total  = len(entries)
    score  = int((strong / total) * 100) if total else 100
    score  = max(0, score - len(reused) * 5 - len(old_entries) * 3)
    score  = min(100, score)

    if   score >= 85: grade = 'A'
    elif score >= 70: grade = 'B'
    elif score >= 50: grade = 'C'
    elif score >= 30: grade = 'D'
    else:             grade = 'F'

    return {
        'total':   total,
        'score':   score,
        'grade':   grade,
        'strong':  strong,
        'fair':    fair,
        'weak':    weak_sites,
        'reused':  list(set(reused)),
        'old':     old_entries,
    }
