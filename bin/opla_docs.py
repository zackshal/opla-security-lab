"""Read a named chapter from the published Markdown books."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BOOKS = tuple(ROOT / 'docs' / name for name in ('GUIDE.md', 'REFERENCE.md', 'COURSE.md'))


def chapter(source):
    path = Path(source)
    if not path.is_absolute():
        path = ROOT / path
    key = path.relative_to(ROOT).as_posix()
    marker = f'<!-- chapter {key} -->\n'
    for book in BOOKS:
        _, found, rest = book.read_text(encoding='utf-8').partition(marker)
        if found:
            text, end, _ = rest.partition('\n<!-- /chapter -->')
            if not end:
                raise ValueError(f'Unterminated chapter {key}')
            return re.sub(r'^#(?=#+ )', '', text, flags=re.MULTILINE) + '\n'
    return path.read_text(encoding='utf-8')
