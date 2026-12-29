"""Partial marking for programming answers.

The student's program is NEVER executed on the server (that would be unsafe).
Each programming question has a "rubric": a list of checkpoints. Every checkpoint
has a label, marks and one or more patterns that must all be found in the code.
The trainer can change the marks on the result page.
"""
import re  # Pattern matching

_STRING = r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\''  # A quoted string (kept as it is)
_COMMENTS = {  # Comment syntax of each language (comments never earn marks)
    'Python': r'#[^\n]*|"""[\s\S]*?"""|' + r"'''[\s\S]*?'''",
    'SQL': r'--[^\n]*|/\*[\s\S]*?\*/',
    'HTML/CSS': r'<!--[\s\S]*?-->|/\*[\s\S]*?\*/',
    'PHP': r'//[^\n]*|/\*[\s\S]*?\*/|#[^\n]*',
}
_C_STYLE = r'//[^\n]*|/\*[\s\S]*?\*/'  # Java, C, C++, C#, JavaScript


def strip_comments(code, language):  # Remove comments but keep text inside quotes
    comment = _COMMENTS.get(language, _C_STYLE)  # Comment pattern for this language
    if language == 'HTML/CSS':  # An apostrophe in HTML text is not a string
        return re.sub(comment, ' ', code)  # Just remove comments
    pattern = re.compile(f'(?P<comment>{comment})|(?P<string>{_STRING})')  # Comment or string
    return pattern.sub(lambda m: ' ' if m.group('comment') else m.group(0), code)  # Drop comments only


def mark_code(code, rubric, language, max_marks):  # Returns {'awarded', 'checks', 'by'}
    clean = strip_comments(str(code or ''), language)  # Code without comments
    flags = re.IGNORECASE if language in ('SQL', 'HTML/CSS', 'PHP') else 0  # Case does not matter in these
    checks, awarded = [], 0  # Result
    for point in rubric:  # Loop over checkpoints
        ok = all(re.search(p, clean, flags) for p in point['patterns'])  # Every pattern must be present
        checks.append({'label': point['label'], 'marks': point['marks'], 'ok': ok})  # Remember
        if ok:  # Checkpoint passed
            awarded += point['marks']  # Add marks
    return {'awarded': min(awarded, max_marks), 'checks': checks, 'by': 'auto', 'note': ''}  # Never above the maximum


def rubric_error(rubric, max_marks):  # Message when a rubric typed in admin is wrong, else ''
    if not rubric:  # Empty rubric = trainer marks by hand
        return ''
    if not isinstance(rubric, list):  # Must be a list
        return 'Rubric must be a list.'
    total = 0  # Marks in the rubric
    for point in rubric:  # Check every checkpoint
        if not (isinstance(point, dict) and isinstance(point.get('label'), str) and type(point.get('marks')) is int
                and point['marks'] > 0 and isinstance(point.get('patterns'), list) and point['patterns']):
            return 'Each item needs "label", "marks" (1 or more) and a non-empty "patterns" list.'
        for p in point['patterns']:  # Check every pattern
            try:
                re.compile(p)
            except (re.error, TypeError):
                return f'Invalid pattern: {p!r}'
        total += point['marks']  # Add up
    if total != max_marks:  # Must match the question marks
        return f'Rubric marks add up to {total}, but the question has {max_marks} marks.'
    return ''
