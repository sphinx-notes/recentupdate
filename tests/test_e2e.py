"""E2E tests for sphinxnotes.recentupdate extension."""

import pytest
from git import Repo


@pytest.mark.sphinx('html', testroot='recentupdate-basic')
def test_recentupdate_basic(app, status, warning):
    app.build()

    html = (app.outdir / 'index.html').read_text(encoding='utf-8')

    # Second commit adds index.rst.
    assert 'Commit: Second commit: add index' in html
    # Root commit only adds conf.py (not a source file), so no doc changes.
    assert 'Commit: First commit: add conf' not in html


@pytest.mark.sphinx('html', testroot='recentupdate-basic')
def test_incremental_build_after_commit(app):
    # index.rst uses load_extra(). Put the directive on a separate page so
    # rereading one cannot accidentally refresh both.
    (app.srcdir / 'updates.rst').write_text(
        ':orphan:\n\nUpdates\n=======\n\n.. recentupdate::\n\n'
        '   Commit: {{ revisions[0].message[0] }}\n',
        encoding='utf-8',
    )
    (app.srcdir / 'other.rst').write_text(
        ':orphan:\n\nOther\n=====\n', encoding='utf-8'
    )
    pages = [app.outdir / 'index.html', app.outdir / 'updates.html']
    message = 'Add other page'
    app.build()
    for page in pages:
        assert 'Commit: Second commit: add index' in page.read_text(encoding='utf-8')

    # Only Git history changes between builds. No source file is touched.
    with Repo(app.srcdir) as repo:
        repo.index.add(['other.rst'])
        repo.index.commit(message)

    app.build()
    for page in pages:
        assert f'Commit: {message}' in page.read_text(encoding='utf-8')


@pytest.mark.sphinx('html', testroot='recentupdate-path-filter')
def test_recentupdate_path_filter(app, status, warning):
    app.build()

    html = (app.outdir / 'index.html').read_text(encoding='utf-8')

    # path='subdir' filters to only commits touching subdir/
    assert 'Commit: Second commit: add subdir/doc' in html
    assert 'Commit: Third commit: add other' not in html
    assert 'Commit: First commit: add files' not in html


@pytest.mark.sphinx('html', testroot='recentupdate-current-doc')
def test_recentupdate_current_doc_filter(app, status, warning):
    app.build()

    html = (app.outdir / 'index.html').read_text(encoding='utf-8')

    # current_doc=True: only commits touching index.rst
    # Root commit only adds conf.py (no docs); second adds other.rst (not index.rst).
    assert 'Commit: Third commit: modify index' in html
    assert 'Commit: Second commit: add other' not in html
    assert 'Commit: First commit: add conf' not in html
